"""Orthographic QA rasterizer. Depth tested each triangle, no reference baked into renders."""
import numpy as np, cv2
from numba import njit
from pathlib import Path
D=Path(__file__).resolve().parent
@njit(cache=True)
def raster(v,f,t,w,h):
    z=np.full((h,w),-1.e6,dtype=np.float32)
    img=np.full((h,w,t.shape[1]),235,dtype=np.uint8)
    for i in range(len(f)):
        a,b,c=f[i]
        p,q,r=v[a],v[b],v[c]
        x0,y0,z0=p
        dx=q[0]-x0;dy=q[1]-y0
        ex=r[0]-x0;ey=r[1]-y0
        det=dx*ey-dy*ex
        if abs(det)<1e-8:continue
        for y in range(max(0,int(min(y0,q[1],r[1]))),min(h,int(max(y0,q[1],r[1]))+1)):
            for x in range(max(0,int(min(x0,q[0],r[0]))),min(w,int(max(x0,q[0],r[0]))+1)):
                u=((x-x0)*ey-(y-y0)*ex)/det
                b1=((y-y0)*dx-(x-x0)*dy)/det
                if u>=0 and b1>=0 and b1+u<=1:
                    d=z0+u*(q[2]-z0)+b1*(r[2]-z0)
                    if d>z[y,x]:
                        z[y,x]=d
                        img[y,x,:]=t[i,:]
    return img,z
def ortho(v,f,t,xy=None,scale=900,w=555,h=1040):
    x,y,z=v.T
    if xy is None:xy=(1.12,0.)
    res=[]
    for u,d in [(x,-y),(-y,-x),(-x,y)]:
        proj=np.column_stack([(u-xy[1])*scale+w/2,(xy[0]-z)*scale,d*scale]).astype('f')
        img,_=raster(proj,f,t,w,h)
        res.append(img)
    return np.hstack(res)
if __name__=='__main__':
 for i in range(2):
    data=np.load(D/f'cache/weld{i}.npz')
    v=data['v'];f=data['f']
    t=data['tone'].astype('uint8')[:,None]
    img=ortho(v,f,t,scale=900 if not i else 535,w=568,h=1020 if not i else 620)
    cv2.imwrite(f'checks/tex{i}.png',img)
