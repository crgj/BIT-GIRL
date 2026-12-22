"""Provenance and matched-sample registration check for this pair of FBXs."""
from pathlib import Path
import hashlib,json,sys
import numpy as np,scipy,cv2
from scipy.spatial import cKDTree
from prepare import starting_pose
D=Path(__file__).resolve().parent
C=D/'cache'
def fingerprint(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file,'sha256').hexdigest()
def compare():
    records=[json.loads((C/f'in{i}.json').read_text(encoding='utf8')) for i in (0,1)]
    files=[Path.home()/'Downloads'/r['name'] for r in records]+[D/'textures/BL01_materials.blend']
    out={'inputs':{p.name:fingerprint(p) for p in files},'python':sys.version.split()[0],
         'numpy':np.__version__,'scipy':scipy.__version__,'cv2':cv2.__version__}
    body,head=[np.load(C/f'weld{i}.npz')['v'] for i in (0,1)]
    ref,q,scale,shift=starting_pose(body,head)
    # Independent random sample for a paired diagnostic.
    q=q[np.random.default_rng(741).choice(len(q),min(80000,len(q)),replace=False)].astype(float)
    reg=np.load(C/'reg.npz')
    tree=cKDTree(ref)
    def result(s,t):
        vals=tree.query(q*s+t,workers=6)[0]*1000.
        return dict(scale=float(s),translation_mm=(t*1000.).tolist(),p50_p90_p95_mm=np.percentile(vals,[50,90,95]).tolist())
    out.update(initial=result(scale,shift),fitted=result(reg['scale'],reg['translation']),samples=len(q))
    from detail import adapt
    ratio=json.loads((D/'checks/standard.json').read_text(encoding='utf8'))
    adjusted=adapt((q*reg['scale']+reg['translation'])*1000,ratio)/1000.
    out['after_proportion_p50_p90_p95_mm']=np.percentile(tree.query(adjusted,workers=6)[0]*1000,[50,90,95]).tolist()
    assert out['fitted']['p50_p90_p95_mm'][0]<out['initial']['p50_p90_p95_mm'][0]
    def count(index,level):
        data=np.load(C/f'{level}{index}.npz')
        v,f=data['v'],data['f']
        if level=='weld':v=1000*v
        if level=='part' and index==1:v=np.load(C/'detail.npz')['head']
        return int((v[:,2][f].mean(1)>880).sum())
    out['triangles_above_880_mm']={'original_body':count(0,'weld'),'assembled_head':count(1,'part')}
    assert out['triangles_above_880_mm']['assembled_head']>out['triangles_above_880_mm']['original_body']
    print(json.dumps(out,ensure_ascii=False,indent=2))
    (D/'checks/registration.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':compare()
