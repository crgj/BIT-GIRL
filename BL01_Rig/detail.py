"""Derive scales and outward-facing fibre bundles from the approved BL-01 plates."""
import json
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates,gaussian_filter1d,maximum_filter,maximum_filter1d
from fit import smooth,C,D
from insignia import stamp
from raster import raster

def measure(body,head):
    spec=(D.parent/'设计规范/白翎-BL01-戰姬設計規範/讀圖資料.js').read_text(encoding='utf8')
    data=json.loads(spec.split('=',1)[1].strip().rstrip(';'))
    top=data['wire'][0]['top']
    target=(data['base']-top)/(data['chin']-top)
    crown=float(head[:,2].max())
    chin=float(head[(abs(head[:,0])<18)&(head[:,1]<-65),2].min())
    base=float(body[abs(body[:,0])<40,2].min())
    scale=(chin-base)/((target-1)*(crown-chin))
    assert .97<scale<1.05
    return dict(target=target,chin_mm=chin,crown_mm=crown,pelvis_mm=base,
                original=(crown-base)/(crown-chin),scale=scale)

def adapt(v,ratio):
    a=np.array([0,0,ratio['chin_mm']])
    # Keep the whole face rigidly similar, easing into the unmodified neck bearing.
    ramp=smooth(v[:,2],837,884)
    ramp=1-(1-ramp)*(1-smooth(-v[:,1],37,62))
    return (v+(v-a)*(ratio['scale']-1)*ramp[:,None]).astype('f')

from filaments import bundles

if __name__=='__main__':
    body,head=[np.load(C/f'part{i}.npz') for i in range(2)]
    ratio=measure(body['v'],head['v'])
    v=adapt(head['v'],ratio)
    after=measure(body['v'],v)
    ratio.update(assembled=after['original'],crown_after_mm=after['crown_mm'])
    print(ratio,flush=True)
    assert abs(after['original']-ratio['target'])<1e-4
    (D/'checks/standard.json').write_text(json.dumps(ratio,indent=2),encoding='utf8')
    extra=dict(head=v)
    for i,part in enumerate([body,head]):
        x,f=stamp(i,v if i else body['v'],part['f'])
        extra['stamp'+str(i)]=x;extra['tri'+str(i)]=f
    paths=np.load(C/'routes.npz')
    for label in paths.files:
        extra[label]=adapt(paths[label],ratio) if label.startswith('H_') else paths[label]
    extra['fibres'],extra['gauge'],extra['tones'],extra['clusters']=bundles(body)
    print('Filaments',extra['fibres'].shape,flush=True)
    np.savez(C/'detail.npz',**extra)
