"""Route paired light guides against sampled surfaces, inside the armour silhouette."""
from fit import C,smooth
import numpy as np
from scipy.ndimage import percentile_filter,gaussian_filter1d
from scipy.interpolate import PchipInterpolator
route={}
def follow(name,pts,sign,control,length,samples,region='front'):
    # Each track is fitted to its own side of the actual surface.
    ctrl=np.array(control)
    z=np.linspace(ctrl[0,0],ctrl[-1,0],samples)
    u=PchipInterpolator(ctrl[:,0],ctrl[:,1])(z)
    x,y,h=pts.T
    if region=='front':a,b=sign*x,-y
    elif region=='back':a,b=sign*x,y
    else:a,b=y,sign*x
    indices=(b>-30)&(h>=z[0]-6)&(h<=z[-1]+6)&(a>u.min()-8)&(a<u.max()+8)
    a,b,h=a[indices],b[indices],h[indices]
    alt=[]
    for xx,zz in zip(u,z):
        radius=((a-xx)/4)**2+((h-zz)/3.2)**2
        p=b[radius<1]
        if len(p)<2:p=b[radius<3]
        alt.append(np.percentile(p,93) if len(p) else np.nan)
    alt=np.array(alt)
    good=np.isfinite(alt)
    if good.mean()<.75:raise RuntimeError(name)
    alt=np.interp(z,z[good],alt[good])
    top=gaussian_filter1d(percentile_filter(alt,75,size=7),2.5)
    # Inner and outer radii at end collars and mechanical recess.
    depth=top+1.35-length*(1-smooth(np.minimum(z-z[0],z[-1]-z),0,9))
    if region=='front':out=np.c_[u*sign,-depth,z]
    elif region=='back':out=np.c_[u*sign,depth,z]
    else:out=np.c_[depth*sign,u,z]
    route[name]=out.astype('f')
v=np.load(C/'part0.npz')['v']
head=np.load(C/'part1.npz')['v']
for sign,side in [(1,'L'),(-1,'R')]:
 follow('B_upper_'+side,v,sign,[(461,214),(501,202),(555,191),(603,176),(641,165)],7.,82)
 follow('B_fore_'+side,v,sign,[(221,257),(294,249),(356,234),(400,224),(444,218)],7.,93)
 follow('B_dorsal_arm_'+side,v,sign,[(458,212),(521,195),(583,181),(642,166)],7.,78,'back')
 follow('B_dorsal_wrist_'+side,v,sign,[(224,259),(282,251),(367,233),(440,219)],7.,89,'back')
 follow('B_neck_'+side,v,sign,[(741,87),(761,61),(785,46),(813,36)],4.,36)
 follow('B_rear_neck_'+side,v,sign,[(729,91),(748,68),(770,54),(792,46),(816,38)],4.8,44,'back')
 follow('B_waist_'+side,v,sign,[(348,78),(379,77),(420,76),(466,84)],4.,52)
 follow('B_back_'+side,v,sign,[(498,38),(538,44),(574,48)],3.4,36,'back')
 follow('H_temple_'+side,head,sign,[(928,37),(964,42),(1003,45),(1040,40)],4.,54,'side')
 follow('H_nape_'+side,head,sign,[(864,38),(895,46),(916,53),(954,50),(985,47)],4.,52,'back')
np.savez(C/'routes.npz',**route)
print(len(route),'paired paths, max step',max(np.linalg.norm(np.diff(p,axis=0),axis=1).max() for p in route.values()))
