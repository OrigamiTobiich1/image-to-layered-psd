"""Require a recorded visual and edit audit bound to the actual PSD export."""
import argparse
import hashlib
import json
from pathlib import Path

from quality import digest

def validate(work, regions, preview, psd, review):
    findings=json.loads(review.read_text(encoding='utf-8-sig'))
    plan=json.loads(regions.read_text(encoding='utf-8-sig'))
    for key,file in [('psd',psd),('preview',preview),('reference',work/'reference.png')]:
        if findings.get(key)!=digest(file):
            raise ValueError('Stale or missing evidence: '+key)
    issues=[]
    for index,(label,_) in enumerate(plan):
        for zoom in (1,2):
            key=f'{index}-{zoom}x'
            record=findings.get('checks',{}).get(key,{})
            proof=work/f'proof-{key}.png'
            if record.get('sha256')!=digest(proof) or record.get('status')!='PASS' or not record.get('note','').strip():
                issues.append(label+' '+key)
    if not plan or issues:
        raise ValueError('Review/repair required: '+', '.join(issues))
    print('Recorded visual review passed. Apply the independent PSD editing checks.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('work','regions','preview','psd','review'):
        p.add_argument(name,type=Path)
    try:
        validate(**vars(p.parse_args()))
    except (ValueError,OSError) as err:
        p.exit(1,str(err)+'\n')
