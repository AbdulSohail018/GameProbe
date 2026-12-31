"""Calibrated visual state assertions for offline game screenshots."""
from pathlib import Path

def match_state(screenshot, template, threshold=.90, region=None):
    import cv2
    if not 0 < threshold <= 1:
        raise ValueError('Threshold must be in (0, 1]')
    scene = cv2.imread(str(screenshot), cv2.IMREAD_GRAYSCALE)
    target = cv2.imread(str(template), cv2.IMREAD_GRAYSCALE)
    if scene is None or target is None:
        return {'status':'BLOCKED','reason':'Missing or unreadable image'}
    if region is not None:
        x,y,w,h = region
        if min(x,y) < 0 or min(w,h) <= 0 or y+h > scene.shape[0] or x+w > scene.shape[1]:
            raise ValueError('Invalid search region')
        scene = scene[y:y+h,x:x+w]
    if any(a < b for a,b in zip(scene.shape,target.shape)) or target.std() < 1:
        return {'status':'BLOCKED','reason':'Invalid or uninformative template'}
    score = float(cv2.minMaxLoc(cv2.matchTemplate(scene,target,cv2.TM_CCOEFF_NORMED))[1])
    return {'status':'PASS' if score >= threshold else 'FAIL','score':score,
            'threshold':threshold,'screenshot':str(Path(screenshot)),'template':str(Path(template))}
