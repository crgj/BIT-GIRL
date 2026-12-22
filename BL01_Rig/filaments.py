"""Depth-guided three-level fibre layout. The first curve in each packet defines its rest flow."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates, gaussian_filter1d, maximum_filter, percentile_filter
from raster import raster
from fit import smooth

# Traces are piecewise cubic guide curves in the frontal plane in mm.
# Half spread, packet count, individual filaments per packet, control knot pairs.
FRONT=[
 (9.4,7,10,[(5,616),(38,648),(82,682),(124,715)]),
 (8.,6,10,[(4,613),(49,635),(87,654),(128,691)]),
 (9.,7,11,[(3,610),(49,616),(90,626),(126,650)]),
 (8.6,7,10,[(4,609),(46,602),(90,603),(128,618)]),
 (9.5,7,11,[(4,607),(55,589),(98,586),(122,594)]),
 (10.,8,10,[(5,607),(43,581),(77,560),(109,548)]),
 (10.,7,10,[(6,603),(50,552),(80,525),(91,491)]),
 (6.8,5,10,[(7,603),(27,563),(54,517),(78,477)]),
 (8.,6,10,[(94,522),(57,466),(7,399),(-21,306),(-14,215)]),
 (7.,6,10,[(81,471),(69,406),(73,341),(59,268),(12,190)]),
 (5.9,5,10,[(7,579),(14,495),(21,420),(31,319),(8,190)]),
 (5.,4,9,[(37,819),(31,794),(28,759),(18,723)]),
 (4.7,4,9,[(57,800),(66,776),(96,750),(123,735)])]
BACK=[
 (10.,6,11,[(27,652),(58,668),(92,689),(134,709)]),
 (9.,6,11,[(28,669),(55,640),(85,612),(116,590)]),
 (10.,6,11,[(27,604),(56,629),(99,658),(125,685)]),
 (8.,6,10,[(27,568),(59,595),(87,613),(116,639)]),
 (8.,6,9,[(29,539),(58,558),(99,579),(124,592)]),
 (8.,6,10,[(29,507),(53,478),(78,444),(89,411)]),
 (9.,6,10,[(29,399),(54,387),(84,366),(112,337)]),
 (8.,6,10,[(24,266),(49,309),(76,328),(126,354)]),
 (6.,4,10,[(39,818),(44,789),(64,758),(106,735)])]
ARM=[
 (7.,5,9,[(147,681),(156,639),(184,573),(208,501)]),
 (7.,5,9,[(204,654),(202,600),(222,521),(220,466)]),
 (4.3,4,8,[(204,439),(218,382),(239,306),(250,247)]),
 (4.,4,8,[(231,435),(249,376),(255,313),(261,244)])]

def projected_surface(v,f,eligible,side):
    px=2.8;u0,z0=910,2450
    xyz=np.column_stack([v[:,0]*px+u0,z0-v[:,2]*px,side*v[:,1]]).astype('f')
    mask,depth=raster(xyz,f,eligible[:,None].astype('uint8'),1820,2120)
    # The upper envelope bridges local gaps in the mechanical substrate.
    top=maximum_filter(depth,9)
    def sample(field,p):
        return map_coordinates(field,[z0-p[...,1]*px,u0+p[...,0]*px],order=1,mode='nearest')
    return sample,top,mask[:,:,0].astype('f')

def link_path(guide,sign,width,projection,t,arm):
    sample,top,mask=projection
    path=CubicSpline(np.linspace(0,1,len(guide)),guide)(t)
    path[:,0]*=sign
    across=np.gradient(path,axis=0)[:,::-1]*[-1.,1.]
    across/=np.linalg.norm(across,axis=1,keepdims=True)
    radius=width*1.33
    offsets=np.linspace(-radius,radius,23)
    candidates=path[None]+offsets[:,None,None]*across
    heights=sample(top,candidates)
    coverage=sample(mask,candidates)
    # Seek illuminated convex bands, penalising deviation from the guide.
    costs=.68*(offsets[:,None]/radius)**2+.045*np.clip(heights.max(0)-heights,0,31)-.6*coverage
    drift=gaussian_filter1d(offsets[costs.argmin(0)],4.2)
    mid=path+across*drift[:,None]
    heights=sample(top,mid)
    good=heights>(-23 if arm else 0)
    if good.mean()<.64:raise RuntimeError((guide,good.mean()))
    h=np.interp(t,t[good],heights[good])
    anchor=gaussian_filter1d(percentile_filter(h,80,size=5),2.4)
    return mid,across,anchor

def bundles(body):
    rng=np.random.default_rng(42051)
    white=np.isin(body['types'][body['ids']],['11','13','07','02'])
    t=np.linspace(0,1,60);falloff=np.sin(t*np.pi)**.78
    taper=smooth(np.minimum(t,1-t),0,.12)
    lines=[];rad=[];tones=[];clusters=0
    for side,guides in [(-1,FRONT),(1,BACK)]:
        proj=projected_surface(body['v'],body['f'],white,side)
        sample,depth,_=proj
        for s in (-1,1):
            for j,(width,groups,n,guide) in enumerate(guides+ARM):
                arm=j>=len(guides)
                mid,across,anchor=link_path(guide,s,width,proj,t,arm)
                for k,center in enumerate(np.linspace(-1,1,groups)):
                    clusters+=1
                    phase=rng.uniform(0,np.pi*2)
                    twist=phase+t*rng.uniform(3.7,8.4)
                    sweep=width*(.26+.74*falloff)*center
                    sway=.69*np.sin(twist)*falloff
                    lift=1.45*(1-center**2)+.65*np.cos(twist)
                    # A few marginal hairs have less pretension. Both ends still enter the same anchor.
                    for l in range(n):
                        a=l*2.399963+twist*.61
                        freedom=l==0 or (l==1 and k%3==0)
                        spread=rng.uniform(.19,1.63)*(.28+.72*falloff)
                        drift=rng.normal(0,.16)*np.sin(t*18+phase)
                        loose=rng.uniform(1.4,8.5)*falloff if freedom else 0.
                        off=sweep+sway+np.sin(a)*spread+drift+loose*np.sign(center)
                        pos=mid+across*off[:,None]
                        cut=sample(depth,pos)
                        fine=gaussian_filter1d(np.clip(cut,anchor-4,anchor+4),1.1)
                        distance=.67*anchor+.33*fine+lift+spread*np.cos(a)+loose
                        distance+=rng.uniform(.65,1.6)+.16*np.sin(12*t+phase)
                        # Seat the tips against the local ray hit, including sloped shoulders.
                        endpoint=np.maximum(np.minimum(cut,anchor)-6.4,anchor-21)
                        distance=taper*distance+(1-taper)*endpoint
                        strand=np.stack([pos[:,0],side*distance,pos[:,1]],axis=1)
                        gauge=(rng.uniform(.095,.157) if freedom else rng.uniform(.165,.314))
                        lines.append(strand)
                        rad.append(gauge*(.78+.22*taper)*(.96+.07*np.sin(t*13+phase)))
                        tones.append(np.clip(.59+rng.normal(0,.17)+.074*np.sin(a+t*8),.09,1))
    print('Bundle count',clusters,'individuals',len(lines),flush=True)
    return tuple(np.asarray(data,'f') for data in [lines,rad,tones])+(clusters,)
