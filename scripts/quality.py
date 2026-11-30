"""Quality intake and reproducible proof sheets. Coordinates are in source pixels."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import csv
import io
import shutil
import subprocess

import numpy as np
from PIL import Image, ImageOps, ImageFilter, ImageDraw

L = Image.Resampling.LANCZOS
BOX = Image.Resampling.BOX


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def metrics(im):
    # Evaluate native pixels at distributed sites; thumbnails hide blur and blocking.
    results = []
    for fy in (0, .5, 1):
        for fx in (0, .5, 1):
            w, h = min(384, im.width), min(384, im.height)
            x, y = int((im.width-w)*fx), int((im.height-h)*fy)
            a = np.asarray(im.crop((x,y,x+w,y+h)).convert('L'), dtype=float)
            if min(a.shape) < 4:
                continue
            dx = np.abs(np.diff(a, axis=1))
            dy = np.abs(np.diff(a, axis=0))
            grad = np.concatenate((dx.ravel(),dy.ravel()))
            edges = grad[grad > 8]
            if not len(edges):
                continue
            lap = 4*a[1:-1,1:-1]-a[:-2,1:-1]-a[2:,1:-1]-a[1:-1,:-2]-a[1:-1,2:]
            seam = [dx[:,(7-x)%8::8].ravel(),dy[(7-y)%8::8,:].ravel()]
            boundary = np.concatenate(seam)
            results.append([np.mean(edges), np.mean(lap**2),
                            max(0,np.mean(boundary)-np.mean(grad)) if len(boundary) else 0,
                            np.median(np.abs(lap))/3])
    return dict(zip(('edge_contrast','laplacian_energy','jpeg_grid_excess','noise_proxy'),
                    np.round(np.median(results,axis=0),3) if results else [0]*4))


def restore(patch, scale, stats, mode="standard"):
    # Mild edge restoration; output is a reference, not recovered ground truth.
    amount = {"fast": 45, "standard": 80, "ultra": 120}[mode]
    patch = patch.filter(ImageFilter.UnsharpMask(radius=1.2, percent=amount, threshold=4))
    # Project residuals onto the enlarged estimate, keeping the observed colors
    # as the constraint. Median filtering only replaces isolated extreme outliers.
    a = np.asarray(patch.convert('RGB'),dtype=np.float32)
    med = np.asarray(patch.filter(ImageFilter.MedianFilter(3)).convert('RGB'),dtype=np.float32)
    if stats['noise_proxy'] > 3 or stats['jpeg_grid_excess'] > 2:
        a += .18*np.clip(med-a,-20,20)
    size = (patch.width*scale,patch.height*scale)
    planes=[]
    for channel in a.transpose(2,0,1):
        low=Image.fromarray(channel)
        est=np.array(low.resize(size,L))
        for _ in range({"fast": 1, "standard": 4, "ultra": 8}[mode]):
            # Optical blur followed by pixel integration, separable three-tap PSF.
            v=np.pad(est,1,mode='edge')
            blurred=(4*est+v[:-2,1:-1]+v[2:,1:-1]+v[1:-1,:-2]+v[1:-1,2:])/8
            residual=channel-np.asarray(Image.fromarray(blurred).resize(low.size,BOX))
            est=np.clip(est+.7*np.array(Image.fromarray(residual).resize(size,L)),0,255)
        planes.append(est)
    return Image.fromarray(np.stack(planes,axis=2).round().astype('uint8'))


def available():
    if os.name=='nt':
        data=(ctypes.c_ulonglong*8)()
        ctypes.cast(data,ctypes.POINTER(ctypes.c_ulong))[0]=64
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(data)):
            return data[2]
    try:
        return os.sysconf('SC_AVPHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')
    except (AttributeError,ValueError):
        return 512*1024**2


def readability(im, lang):
    exe=shutil.which('tesseract')
    if not exe:
        return {'status':'OCR unavailable; compare glyph crops at both zooms'}
    sample=io.BytesIO()
    preview=im.copy()
    preview.thumbnail((1800,1800))
    preview.convert('RGB').save(sample,format='PNG')
    result=subprocess.run([exe,'stdin','stdout','-l',lang,'tsv'],input=sample.getvalue(),
                          capture_output=True,timeout=120)
    if result.returncode:
        return {'status':'OCR unavailable for selected language','language':lang}
    rows=csv.DictReader(io.StringIO(result.stdout.decode('utf8')),delimiter='\t')
    words=[(r['text'],float(r['conf'])) for r in rows if r.get('text','').strip() and float(r['conf'])>=0]
    return {'status':'review' if not words or min(c for _,c in words)<75 else 'sample recognized',
            'language':lang,'uncertain':[w for w,c in words if c<75],'sample_words':len(words)}


def gpu_photo(args, ref, scale):
    # ncnn manages Vulkan buffers; use smaller tiles on low-memory or unknown GPUs.
    tile=64
    probe=shutil.which('nvidia-smi')
    if probe:
        result=subprocess.run([probe,'--query-gpu=memory.free','--format=csv,noheader,nounits'],
                              capture_output=True,text=True,timeout=15)
        try:
            tile=192 if min(map(int,result.stdout.split()))>=4096 else 64
        except ValueError:
            pass
    for block in (tile,32):
        result=subprocess.run([str(args.ncnn),'-i',str(args.source),'-o',str(ref),
                               '-m',str(args.models),'-n',args.model,'-s',str(scale),'-t',str(block)],
                              capture_output=True,timeout=1800)
        if result.returncode==0 and ref.is_file():
            with Image.open(ref) as candidate, Image.open(args.source) as original:
                if candidate.size==tuple(n*scale for n in original.size):
                    candidate.load()
                    return True
    return False


def intake(args):
    out=args.work
    out.mkdir(parents=True,exist_ok=True)
    src=args.source
    with Image.open(src) as raw:
        im=ImageOps.exif_transpose(raw)
        stats=metrics(im)
        small=min(im.size)
        scale=4 if small<600 else 2 if small<1200 or stats['jpeg_grid_excess']>2 or (0<stats['edge_contrast']<23) else 1
        reading=readability(im,args.language)
        if args.text and reading['status']=='review' and scale==1:
            scale=2
        ref=out/'reference.png'
        signature=digest(src)
        report=dict(source=str(src.resolve()),sha256=signature,size=im.size,scale=scale,mode=args.mode,metrics=stats,
                    readability=reading,
                    method='original' if scale==1 else 'iterative back projection')
        if scale==1:
            im.save(ref)
        elif args.photo and args.ncnn and args.models and gpu_photo(args,ref,scale):
            report['method']='Real-ESRGAN ncnn Vulkan'
        else:
            ram=available()
            tile=max(32,min(384,int((ram/90/scale**2)**.5)))
            version=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]
            cache=out/('tiles-'+signature[:16]+'-'+version+'-'+str(tile)+'-'+args.mode)
            cache.mkdir(exist_ok=True)
            # Stream assembled scanlines through a disk-backed buffer.
            buf=np.memmap(out/'reference.buffer',mode='w+',dtype='uint8',shape=(im.height*scale,im.width*scale,4))
            for y in range(0,im.height,tile):
                for x in range(0,im.width,tile):
                    right,bottom=min(im.width,x+tile),min(im.height,y+tile)
                    f=cache/f'{x}-{y}.png'
                    if not f.exists():
                        left,top=max(0,x-12),max(0,y-12)
                        patch=im.crop((left,top,min(im.width,right+12),min(im.height,bottom+12))).convert('RGBA')
                        result=restore(patch,scale,stats,args.mode)
                        result.putalpha(patch.getchannel('A').resize(result.size,L))
                        cut=result.crop(tuple(v*scale for v in (x-left,y-top,right-left,bottom-top)))
                        cut.save(f.with_suffix('.tmp'),format='PNG')
                        f.with_suffix('.tmp').replace(f)
                    with Image.open(f) as part:
                        buf[y*scale:bottom*scale,x*scale:right*scale]=np.asarray(part)
            Image.fromarray(buf).save(ref,icc_profile=im.info.get('icc_profile'))
            del buf
            (out/'reference.buffer').unlink()
        report['reference_sha256']=digest(ref)
        (out/'quality.json').write_text(json.dumps(report,indent=2),encoding='utf8')


def proof(args):
    out=args.work
    q=json.loads((out/'quality.json').read_text())
    if digest(args.source)!=q['sha256'] or digest(out/'reference.png')!=q['reference_sha256']:
        raise SystemExit('Source or reference changed; repeat intake')
    with Image.open(args.source) as a, Image.open(out/'reference.png') as b, Image.open(args.preview) as c:
        a=ImageOps.exif_transpose(a)
        if a.size!=c.size: raise SystemExit('Canvas dimensions differ')
        regions=json.loads(args.regions.read_text(encoding='utf-8-sig'))
        if not regions: raise SystemExit('Missing review regions')
        for i,(label,box) in enumerate(regions):
            x,y,r,h=box
            if not (0<=x<r<=a.width and 0<=y<h<=a.height): raise ValueError(box)
            native=a.crop(box).convert('RGB')
            ref=b.crop(tuple(n*q['scale'] for n in box)).convert('RGB')
            final=c.crop(box).convert('RGB')
            for z in (1,2):
                sz=(native.width*z,native.height*z)
                sheet=Image.new('RGB',(3*sz[0],sz[1]),'white')
                for k,p in enumerate((native,ref,final)):
                    sheet.paste(p.resize(sz,L if k==1 else Image.Resampling.NEAREST),(k*sz[0],0))
                sheet.save(out/f'proof-{i}-{z}x.png')
        print('Review source / enhanced / PSD export sheets; record each region verdict before delivery.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['prepare','proof'])
    parser.add_argument('source',type=Path)
    parser.add_argument('work',type=Path)
    parser.add_argument('--regions',type=Path)
    parser.add_argument('--preview',type=Path)
    parser.add_argument('--language',default='eng')
    parser.add_argument('--text',action='store_true')
    parser.add_argument('--mode', choices=['fast','standard','ultra'], default='standard')
    parser.add_argument('--photo',action='store_true')
    parser.add_argument('--ncnn',type=Path)
    parser.add_argument('--models',type=Path)
    parser.add_argument('--model',default='realesrgan-x4plus')
    args=parser.parse_args()
    (intake if args.stage=='prepare' else proof)(args)
