"""Canonical index buffers, embedded diffuse evidence, disconnected pieces and rigid registration."""
from pathlib import Path
import numpy as np, cv2
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parent
C=D/'cache'
def prep(i):
    src=np.load(C/f'src{i}_0.npz')
    s=src['v'];f=src['f']
    uv=np.load(C/f'uv{i}.npy')
    assert uv.shape==(f.size,2)
    pix=cv2.imdecode(np.fromfile(next(C.glob('map%d_texture_pbr_20260108.*'%i)),np.uint8),0)
    h,w=pix.shape
    uv=uv.reshape(-1,3,2)
    # Sample interiors of atlas triangles without dark bleed across UV seams.
    mid=uv.mean(axis=1)
    samples=np.stack([mid,.66*mid+.34*uv[:,0],.66*mid+.34*uv[:,1],.66*mid+.34*uv[:,2]])
    x=np.clip((samples[:,:,0]*w).astype('i'),0,w-1)
    y=np.clip(((1-samples[:,:,1])*h).astype('i'),0,h-1)
    value=pix[y,x].mean(axis=0).astype('f')
    del x,y,pix,samples
    # UV seams in the imports use split vertices. Merge by FBX position for connectivity.
    t=np.rint(s*1e6).astype(np.int64)
    _,idx,inv=np.unique(((t[:,0]*2200000+t[:,1])*2200000+t[:,2]),return_index=True,return_inverse=True)
    v=s[idx];f=inv[f].astype('i')
    a=coo_matrix((np.ones(f.size,'b'),(f.ravel(),np.roll(f,1,1).ravel())),shape=(len(v),len(v))).tocsr()
    n,cp=connected_components(a,directed=False)
    size=np.bincount(cp)
    print('source',i,'pts',len(v),'parts',n,sorted(size,reverse=True)[:14],np.percentile(value,[1,10,25,50,75,90,99]),flush=True)
    keep=(f[:,0]!=f[:,1])&(f[:,2]!=f[:,0])&(f[:,1]!=f[:,2])
    np.savez(C/f'weld{i}.npz',v=v,f=f[keep],tone=value[keep],uv=uv[keep],cp=cp)
def starting_pose(body,head):
    ref=body[body[:,2]>.803]
    # Start at the cranial width ratio and match the crowns. Head orientation is preserved.
    scale=np.ptp(ref[:,0])/np.ptp(head[:,0])
    t=np.array([-.0005,.008,ref[:,2].max()-scale*head[:,2].max()])
    return ref,head[head[:,2]>.21],scale,t

def register():
    body=np.load(C/'weld0.npz')['v']
    head=np.load(C/'weld1.npz')['v']
    ref,sample,scale,t=starting_pose(body,head)
    rng=np.random.default_rng(205)
    sample=sample[rng.choice(len(sample),min(len(sample),60000),replace=False)].astype(float)
    tree=cKDTree(ref)
    for step in range(35):
        dist,ind=tree.query(sample*scale+t,workers=6)
        # IRLS with symmetric X prior. Do not stretch facial features.
        w=1/(1+(dist/(.012 if step<12 else .005))**2)
        w=w[:,None]/w.sum()
        q=ref[ind]
        mu=(w*sample).sum(0);nu=(w*q).sum(0)
        scale=(w*(sample-mu)*(q-nu)).sum()/(w*(sample-mu)**2).sum()
        t=nu-scale*mu
    print('fit',scale,t,np.percentile(dist,[50,90,95]),flush=True)
    np.savez(C/'reg.npz',scale=scale,translation=t)
    head=head*scale+t
    for h in np.arange(.800,.881,.005):
        a=[]
        for p in [ref,head]:
            q=p[abs(p[:,2]-h)<.002]
            if not len(q):continue
            a.extend([q.min(0)[:2],q.max(0)[:2]])
        print('section',round(h,3),np.round(np.array(a).ravel()*1000,1))
if __name__=='__main__':
    for i in range(2):prep(i)
    register()
