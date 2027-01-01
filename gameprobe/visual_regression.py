"""Compare calibrated images; never infer a game bug from one difference."""
import hashlib
import json
from pathlib import Path

def compare(reference,candidate,output,mask=None,max_changed=.01,pixel_threshold=20):
    import numpy as np
    from PIL import Image
    if not 0<=max_changed<=1 or not 0<=pixel_threshold<=255:
        raise ValueError('Invalid visual thresholds')
    a=np.asarray(Image.open(reference).convert('RGB'),dtype=np.int16)
    b=np.asarray(Image.open(candidate).convert('RGB'),dtype=np.int16)
    if a.shape!=b.shape:
        return {'status':'INCONCLUSIVE','reason':'Reference and candidate dimensions differ'}
    valid=np.ones(a.shape[:2],dtype=bool)
    if mask:
        m=np.asarray(Image.open(mask).convert('L'))
        if m.shape!=valid.shape: raise ValueError('Mask dimensions differ')
        valid=m>0
    if not valid.any(): raise ValueError('Mask excludes every pixel')
    delta=np.max(np.abs(a-b),axis=2)
    changed=(delta>pixel_threshold)&valid
    fraction=float(changed.sum()/valid.sum())
    heat=np.zeros(a.shape,dtype=np.uint8)
    heat[:,:,0]=np.where(valid,np.minimum(delta*4,255),0)
    out=Path(output);out.mkdir(parents=True,exist_ok=False)
    Image.fromarray(heat).save(out/'heatmap.png')
    result={'status':'PASS' if fraction<=max_changed else 'FAIL','changed_fraction':fraction,
            'mean_absolute_channel_delta':float(np.abs(a-b)[valid].mean()),
            'pixel_threshold':pixel_threshold,'max_changed':max_changed,
            'reference_sha256':hashlib.sha256(Path(reference).read_bytes()).hexdigest(),
            'candidate_sha256':hashlib.sha256(Path(candidate).read_bytes()).hexdigest(),
            'note':'FAIL indicates a visual difference beyond budget, not a confirmed product defect.'}
    (out/'result.json').write_text(json.dumps(result,indent=2))
    return result

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('reference');p.add_argument('candidate')
    p.add_argument('output');p.add_argument('--mask');a=p.parse_args()
    r=compare(a.reference,a.candidate,a.output,a.mask)
    print(r);raise SystemExit({'PASS':0,'FAIL':1,'INCONCLUSIVE':3}[r['status']])
