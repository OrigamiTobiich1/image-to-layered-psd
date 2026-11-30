import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
QUALITY = ROOT / 'scripts' / 'quality.py'
TRACE = ROOT / 'scripts' / 'trace-vector.py'

class PipelineTests(unittest.TestCase):
    def test_four_inputs_and_modes(self):
        with tempfile.TemporaryDirectory(dir=ROOT.parent) as tmp:
            base = Path(tmp)
            for name, size, mode in [('sharp', (1200,1200), 'fast'), ('low', (80,60), 'standard'), ('blur', (120,100), 'ultra'), ('infographic', (180,120), 'standard')]:
                im = Image.new('RGB', size, 'white')
                draw = ImageDraw.Draw(im)
                draw.rectangle((10,10,size[0]-11,size[1]-11), outline='black', width=3)
                draw.line((15,size[1]//2,size[0]-15,size[1]//2), fill='blue', width=2)
                draw.text((20,20), 'PLAN 42', fill='black')
                if name == 'blur': im = im.filter(ImageFilter.GaussianBlur(1.2))
                src = base / (name+'.png'); im.save(src)
                out = base / name
                subprocess.run([sys.executable,str(QUALITY),'prepare',str(src),str(out),'--mode',mode],check=True)
                q = json.loads((out/'quality.json').read_text())
                self.assertEqual(q['mode'], mode)
                with Image.open(out/'reference.png') as ref:
                    self.assertEqual(ref.size, tuple(x*q['scale'] for x in size))
                self.assertTrue(q['reference_sha256'])
                regions=base/(name+'.json'); regions.write_text(json.dumps([['all',[0,0,*size]]]))
                subprocess.run([sys.executable,str(QUALITY),'proof',str(src),str(out),'--preview',str(src),'--regions',str(regions)],check=True)
                self.assertTrue((out/'proof-0-2x.png').exists())
                if name == 'low':
                    vector=base/'trace.svg'
                    subprocess.run([sys.executable,str(TRACE),str(src),str(vector)],check=True)
                    self.assertIn('viewBox="0 0 80 60"',vector.read_text())
                    self.assertIn('<path',vector.read_text())
                # A cached repeat must reproduce the reference byte-for-byte.
                subprocess.run([sys.executable,str(QUALITY),'prepare',str(src),str(out),'--mode',mode],check=True)
                self.assertEqual(q['reference_sha256'],json.loads((out/'quality.json').read_text())['reference_sha256'])

if __name__ == '__main__': unittest.main()
