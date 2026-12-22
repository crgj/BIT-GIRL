"""Local comparison under isolated dual-quaternion hinge rotations (screw axis=X)."""
import numpy as np,json
from pathlib import Path
from fit import smooth
D=Path(__file__).resolve().parent
part=np.load(D/'cache/part0.npz')
v,f=part['v'].astype(float),part['f']
out={}
for side,sg,angle in [('R',-1,-66),('L',1,-60)]:
    keep=(v[:,0]*sg>159)&(abs(v[:,2]-443)<49)
    tv=f[keep[f].all(1)]
    e=np.unique(np.sort(np.concatenate([tv[:,[0,1]],tv[:,[1,2]],tv[:,[2,0]]]),axis=1),axis=0)
    idx,local=np.unique(e,return_inverse=True)
    a,b=local.reshape(-1,2).T
    p=v[idx]-[sg*217,21,443]
    lengths=np.linalg.norm(p[a]-p[b],axis=1)
    ok=lengths>.3
    def trial(fore):
        weight=np.rint(fore*512)/512
        theta=angle*np.pi/360
        t=2*np.arctan2(weight*np.sin(theta),1-weight+weight*np.cos(theta))
        x,y,z=p.T
        q=np.stack([x,y*np.cos(t)-z*np.sin(t),z*np.cos(t)+y*np.sin(t)],axis=1)
        strain=np.linalg.norm(q[a]-q[b],axis=1)[ok]/lengths[ok]
        return dict(count=int(len(strain)),outside=int(((strain>1.5)|(strain<.5)).sum()),
          p01_p50_p99=np.percentile(strain,[1,50,99]).tolist())
    res={}
    x,y,z=v[idx].T
    res['original']=trial(1-smooth(z-.20*(abs(x)-218),404,474))
    for width in (92,108,124,140,156):
        res[str(width)]=trial(1-smooth(z+.16*(abs(x)-217),443-width/2,443+width/2))
    out[side]=res
    for name,r in res.items():print(side,name,r['count'],r['outside'],np.round(r['p01_p50_p99'],3))
(D/'checks/elbow.json').write_text(json.dumps(out,indent=2),encoding='utf8')
