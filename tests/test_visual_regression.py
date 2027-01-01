import pytest
pytest.importorskip('PIL')
np=pytest.importorskip('numpy')
from PIL import Image
from gameprobe.visual_regression import compare

def test_known_change(tmp_path):
    a=np.zeros((20,20,3),dtype=np.uint8);b=a.copy();b[:10]=255
    Image.fromarray(a).save(tmp_path/'a.png');Image.fromarray(b).save(tmp_path/'b.png')
    r=compare(tmp_path/'a.png',tmp_path/'b.png',tmp_path/'out')
    assert r['status']=='FAIL' and r['changed_fraction']==.5
    assert (tmp_path/'out'/'heatmap.png').is_file()

def test_identical(tmp_path):
    p=tmp_path/'a.png';Image.new('RGB',(20,20)).save(p)
    assert compare(p,p,tmp_path/'out')['status']=='PASS'

def test_mask(tmp_path):
    a=np.zeros((20,20,3),dtype=np.uint8);b=a.copy();b[:10]=255
    mask=np.zeros((20,20),dtype=np.uint8);mask[10:]=255
    for name,im in [('a',a),('b',b),('mask',mask)]: Image.fromarray(im).save(tmp_path/(name+'.png'))
    assert compare(tmp_path/'a.png',tmp_path/'b.png',tmp_path/'out',tmp_path/'mask.png')['status']=='PASS'
