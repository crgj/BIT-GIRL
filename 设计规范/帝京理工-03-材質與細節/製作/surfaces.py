"""DIT 03 · physical swatches. Coordinates repeat over one square, dimensions in mm.
The geometry, yarn crossings and filaments are synthetic. No photographs are sampled.
"""
from pathlib import Path
import numpy as np, cv2,json
LIB=Path(__file__).resolve().parents[1]/'材質'
N=2048
U,V=np.meshgrid((np.arange(N,dtype=np.float32)+.5)/N,(np.arange(N,dtype=np.float32)+.5)/N)
T=np.float32(np.pi*2)
def noise(w,h=None,seed=0):
    h=h or w
    raw=np.random.default_rng(seed).standard_normal((h,w),dtype='f')
    return cv2.remap(raw,U*w,V*h,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def wave(q):return np.cos(T*q)
def cell(q):return q-np.floor(q+.5)
def clamp(a):return np.clip(a,0,1)
def smooth(a):
    a=clamp(a)
    return a*a*(3-2*a)
def crossing(u,v,cycles,filaments=6):
    # Raised warp and weft exchange places every crossing. Fibre twist follows yarn.
    warp=clamp(1-(cell(u)/.492)**2)**.54
    lift=.5+.5*wave((v-np.round(u))/cycles)
    twist=.5+.5*wave(u*filaments+v*2+.24*wave(v/2))
    return (warp*(.36+.64*lift)*(.88+.12*twist))**.88
def frost():
    u=40*U+.034*noise(14,19,1)+.071*wave(V*20)
    v=40*V+.043*noise(19,14,2)
    a=crossing(u,v,2,5)
    b=crossing(v+1,u,2,5)
    y=np.maximum(a,b)
    grain=noise(1000,1300,211)
    return .28*y+.009*grain, .755+.317*y+.021*grain+.013*noise(24,30,21),.72-.13*y+.032*grain,{}
def knit():
    # V-shaped paired stitches. The centreline bends towards the next course.
    u=30*U+.02*noise(21,31,4)
    v=43*V+.035*noise(23,24,8)
    def leg(s):
        a=s*cell(u)-.212-.083*np.sin(T*v)
        shaft=clamp(1-(a/.218)**2)**.53
        return shaft*(.52+.46*wave(v+(.05 if s==1 else -.05))*.70)*(.84+.16*wave(15*a+s*v))
    z=leg(1)+leg(-1)
    joint=.38*clamp(1-(cell(v-.30)/.22)**2)*clamp(1-(cell(u)/.35)**2)
    z=np.maximum(z,joint)
    g=noise(1151,1281,91)
    return .36*z+.009*g, .68+.49*z+.06*g+.03*noise(26,30,10), .6+.16*z+.046*g,{}
def mesh():
    x=18*U;y=20*V
    d=np.hypot(cell(x+np.round(y)*.5),cell(y)*.9)
    aperture=smooth((d-.235)/.044)
    rim=np.exp(-((d-.327)/.038)**2)
    yarn=np.maximum(crossing(90*U,90*V,2,4),crossing(90*V+1,90*U,2,4))
    n=noise(1012,1243,321)
    z=.42*smooth((d-.215)/.125)+.025*rim+.092*yarn+.005*n
    return z,(.69+.36*yarn+.08*n+.11*rim)*(.34+.66*aperture),.59+.11*yarn+.035*n,{'Opacity':aperture}
def relief():
    # Closed superellipses, softened at the axes. Vanishing amplitude before tile boundary.
    x,y=U-.5,V-.5
    p=(abs(1.03*x)**3.4+abs(y+.043*np.cos(6*x)*np.cos(8*y))**3.4)**(1/3.4)
    fade=smooth((p-.048)/.06)*smooth((.475-p)/.05)
    rings=(.5+.5*wave(33*p+4.7*p*p))**1.34
    n=noise(1450,1450,922)
    return .275*rings*fade+.004*n,.992+.006*n-.035*fade*(1-rings),.413+.03*n-.095*rings*fade,{}
def alloy():
    broad=noise(7,515,5); fine=noise(18,1580,88)
    g=noise(1536,1777,6)
    brush= .58*fine+.36*broad+.18*g
    return .009*brush,.99+.054*brush,.33+.092*brush+.012*noise(22,17,221),{}
def porcelain():
    g=noise(1231,1399,222)
    grain=.34*noise(216,216,62)+.63*g+.19*noise(810,810,93)
    return .0042*grain, .998+.008*grain,.364+.041*g+.015*grain,{}
ITEMS=[
('M01','霜白平織','Polar weave',(219,226,232),32,0,frost),
('M02','石墨針織','Graphite knit',(43,48,55),32,0,knit),
('M03','錯列透孔','Vent mesh',(55,60,65),48,0,mesh),
('M04','等高壓紋','Contour relief',(197,205,213),84,0,relief),
('M05','冷鈦拉絲','Satin titanium',(159,167,177),65,1,alloy),
('M06','霧白陶層','Pearl ceramic',(215,221,228),24,0,porcelain)]
def save(p,data):
    cv2.imencode('.png',data,[cv2.IMWRITE_PNG_COMPRESSION,4])[1].tofile(str(p))
def write(item):
    k,title,en,tint,mm,metal,fn=item
    folder=LIB/k
    folder.mkdir(parents=True,exist_ok=True)
    z,b,rough,extra=fn()
    # Periodic central differences. V in a PNG runs downwards, OpenGL's tangent Y upwards.
    dz=lambda ax:(np.roll(z,-1,axis=ax)-np.roll(z,1,axis=ax))*(N/(2*mm))
    normal=np.stack([-dz(1),dz(0),np.ones_like(z)],axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    rgb=clamp(b[:,:,None]*np.array(tint,'f')/255)
    lo=float(z.min());hi=float(z.max())
    save(folder/'Color.png',np.rint(rgb[:,:,::-1]*255).astype('uint8'))
    save(folder/'NormalGL.png',np.rint((normal[:,:,::-1]+1)*127.5).astype('uint8'))
    save(folder/'Height.png',np.rint(clamp((z-lo)/(hi-lo))*65535).astype('uint16'))
    for name,d in dict(Roughness=rough,**extra).items():
        save(folder/(name+'.png'),np.rint(clamp(d)*255).astype('uint8'))
    return dict(id=k,name=title,en=en,repeat_mm=mm,metallic=metal,height_mm=round(hi-lo,6),
        height_midlevel=round(-lo/(hi-lo),6),extra=list(extra),resolution=N)
def generate():
    records=[]
    for item in ITEMS:
        records.append(write(item))
        print(records[-1],flush=True)
    (LIB/'materials.json').write_text(json.dumps(records,indent=2,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':generate()
