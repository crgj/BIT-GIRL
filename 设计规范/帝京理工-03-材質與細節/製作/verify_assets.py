"""Verify the exported master and individual transparent decals without raster edits."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
import cv2
ROOT=Path(__file__).resolve().parents[1]
def check(path):
    svg=ET.parse(path.with_suffix('.svg')).getroot()
    assert not any(node.tag.rsplit('}',1)[-1] in ('image','text') for node in svg.iter()),path
    im=cv2.imdecode(np.fromfile(str(path.with_suffix('.png')),np.uint8),cv2.IMREAD_UNCHANGED)
    assert im.shape[2]==4 and im.shape[1]==1800,path
    a=im[:,:,3]
    assert a.min()==0 and a.max()==255,path
    return a
def validate():
    for variant in ('圖形','正式','橫式'):
        baseline=check(ROOT/'校徽'/(variant+'-墨色'))
        for tone in ('反白','冰藍','夜光'):
            name=ROOT/'校徽'/(variant+'-'+tone)
            assert np.array_equal(check(name),baseline),name
        if variant=='圖形':
            assert np.abs(baseline.astype(float)-baseline[:,::-1]).mean()<.5
    cards=json.loads((ROOT/'元件/index.json').read_text('utf8'))
    assert len(set(it['code'] for it in cards))==24
    for it in cards:
        a,b=(check(ROOT/'元件'/tone/it['code']) for tone in ['墨色','反白'])
        assert np.array_equal(a,b)
        assert not any(row.max() for row in (a[:,0],a[:,-1],a[0],a[-1])),it
    print('Verified 12 badge and 48 decal pairs. All text outlined. Alpha masks match.')
if __name__=='__main__': validate()
