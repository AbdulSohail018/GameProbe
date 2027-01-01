import os
import pytest
from gameprobe.profiling import memory_trend,collect
from gameprobe.frame_analysis import analyze,diagnose

def test_frame_distribution():
    r=analyze([10]*999+[100])
    assert r['point_one_percent_low_fps']==10
    assert r['p50_ms']==10
    assert r['point_one_percent_low_sample_count']==1

def test_memory_slope():
    r=memory_trend([{'seconds':i*60,'rss_bytes':i*1048576} for i in range(3)])
    assert r['slope_mib_per_min']==1
    with pytest.raises(ValueError): memory_trend([{'seconds':0,'rss_bytes':1}]*3)

def test_real_process_sampling():
    r=collect(os.getpid(),seconds=1,interval=.15)
    assert len(r['samples'])>=3
    assert r['samples'][0]['rss_bytes']>0
    assert r['samples'][1]['threads']

def test_hypothesis_only():
    assert diagnose({'fps':40,'p95_ms':30},98)[1]['hypothesis']=='Possible GPU saturation'
