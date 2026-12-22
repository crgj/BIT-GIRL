"""Procedural two-scale tangent normal from a periodic height field. No source photos."""
from pathlib import Path
import numpy as np
import cv2,json
from scipy.ndimage import gaussian_filter
D=Path(__file__).resolve().parent
N=2048
rng=np.random.default_rng(231227)
def band(sx,sy):
    f=gaussian_filter(rng.standard_normal((N,N),dtype=np.float32),(sy,sx),mode='wrap')
    return (f-f.mean())/f.std()
# Orange peel, levelling traces and a fine stochastic mould surface.
height=band(20,18)*1.7+band(4,4)*.53+band(1.,1.)*.077+band(39,1.4)*.028
dx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*.5
dy=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*.5
# Invert V derivative because PNG rows increase downwards.
normal=np.stack([-dx,dy,np.ones_like(dx)],axis=2)
normal/=np.linalg.norm(normal,axis=2,keepdims=True)
out=D/'textures';out.mkdir(exist_ok=True)
file=out/'BL01_Hardcoat_Normal_2K.png'
cv2.imencode('.png',np.rint(32767.5*(normal[:,:,::-1]+1)).astype(np.uint16))[1].tofile(file)
check=cv2.imdecode(np.fromfile(file,np.uint8),cv2.IMREAD_UNCHANGED).astype(float)/32767.5-1.
assert check.shape==(N,N,3) and np.max(abs(np.linalg.norm(check,axis=2)-1))<3.e-5
print(file.name,normal.std((0,1)),file.stat().st_size)
