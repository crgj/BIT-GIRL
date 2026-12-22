"""BL-01 interface, shell classification and continuous skeletal weights. Dimensions in mm."""
from pathlib import Path
import numpy as np

D=Path(__file__).resolve().parent; C=D/'cache'
def smooth(x,lo,hi):
    t=np.clip((x-lo)/(hi-lo),0.,1.)
    return t*t*(3.-2.*t)

def section(v,f,uv,tone,h,side,region=None):
    # Clip triangles along a horizontal socket plane. A crossing edge
    # creates one shared position, with per-corner UV interpolation at seams.
    inside=(v[:,2]-h)*side>=0
    if region is not None:
        plane=inside
        inside=plane|~region
        selected=inside[f]
        crossing=selected.any(1)&~selected.all(1)
        if np.any(selected[crossing]!=plane[f[crossing]]):
            raise ValueError('The protected region must not cut through a discarded triangle')
    keep=inside[f]
    n=keep.sum(1); whole=n==3; mixed=(n==1)|(n==2)
    tri=f[mixed]; m=n[mixed]; mask=keep[mixed]
    row=np.arange(len(tri))[:,None]
    roll=(np.argmax(mask==(m==1)[:,None],axis=1)[:,None]+np.arange(3))%3
    tri=tri[row,roll]; tu=uv[mixed][row,roll]
    edges=np.stack([tri[:,[0,1]],tri[:,[0,2]]],axis=1).reshape(-1,2)
    pair,remap=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True)
    a,b=v[pair[:,0]],v[pair[:,1]]
    mix=(h-a[:,2])/(b[:,2]-a[:,2]);extra=a+(b-a)*mix[:,None]
    ii,jj=remap.reshape(-1,2).T+len(v)
    v=np.vstack((v,extra));p,q,r=tri.T
    s=tu[:,0:1]; k=(h-v[p,2])[:,None]/(v[tri[:,1:],2]-v[p,2,None])
    add=s+k[:,:,None]*(tu[:,1:]-s)
    tuv=np.concatenate([tu,add],axis=1)
    ind=np.column_stack((p,q,r,ii,jj))
    fs=[f[whole]];us=[uv[whole]];ts=[tone[whole]]
    for count,order in [(1,[0,3,4]),(2,[3,1,2]),(2,[3,2,4])]:
        sel=m==count
        fs.append(ind[sel][:,order]);us.append(tuv[sel][:,order]);ts.append(tone[mixed][sel])
    newf=np.vstack(fs)
    used,new=np.unique(newf,return_inverse=True)
    return v[used].astype('f'),new.reshape(-1,3).astype('i'),np.vstack(us).astype('f'),np.concatenate(ts)

def adjacency(v,f):
    from scipy.sparse import coo_matrix
    a=f.ravel();b=np.roll(f,1,axis=1).ravel()
    adj=coo_matrix((np.ones(len(a),'f'),(a,b)),shape=(len(v),)*2).tocsr()
    adj+=adj.T
    adj.data[:]=1
    adj.data*=np.repeat(1./np.diff(adj.indptr),np.diff(adj.indptr))
    return adj

def features(v,f,tone,adj):
    count=np.bincount(f.ravel())
    # Smooth across imported UV charts and suppress baked black topology lines.
    mean=np.bincount(f.ravel(),np.repeat(tone,3))/count
    high=np.zeros(len(v),'f')
    np.maximum.at(high,f.ravel(),np.repeat(tone,3))
    t=(mean*.64+high*.36).astype('f')
    for _ in range(6):t=.35*t+.65*(adj@t)
    return t[f].mean(1)

def head_mats(x,y,z,t,raw):
    # Preserve the optical seam and the nasal / oral recesses from the actual
    # FBX luminance, gate them by location so that UV wire strokes are rejected.
    edge=np.interp(z,[822,858,890,914,934,952,973,990,1020,1045,1077],[-65,-56,-39,-45,-46,-44,-50,-36,-20,-30,-64])
    facial=(z>851)&(y<edge)&(x<np.interp(z,[851,899,922,975,1025,1062],[39,67,75,78,75,66]))
    ear=((y+35)/26)**2+((z-937)/25)**2
    mid=((t>136)&(z<898))|((t>142)&(x>68))
    mat=np.where(t<93,'05',np.where(mid,'07','03'))
    mat[(t>121)&(z>925)&(x<67)&(y>15)]='06'
    mat[facial]='PF'
    mat[(ear<1.03)&(x>60)]='02'
    mat[(ear<.46)&(x>60)]='03'
    slit=((abs(z-968)<7)&(x>13)&(x<62))|((abs(z-900)<6)&(x<28))|((abs(z-931)<5)&(x<19))
    mat[facial&slit&(raw<52)]='05'
    mat[(z>993)&(y>14)&(x<65)]='03'
    mat[(z>844)&(z<927)&(y>-13)&(x<24)]='04'
    return mat

def body_mats(x,y,z,t):
    arm=x>np.interp(z,[0,320,405,490,565,615,685,760,820],[182,186,157,133,139,144,132,128,125])
    rear=y>10
    trunk=(~arm)&(z>252)&(z<765)&(x>9)
    m=np.where(t<65,'04','03')
    m[trunk&(t>105)]='11'
    m[trunk&(t>139)]='13'
    m[arm&(t>122)]='11'
    m[(x<13)&(y<0)&(t>90)]='07'
    m[rear&(x<25)]='03'
    m[(z>743)&(t>114)]='07'
    m[arm&(z<213)]='03'
    # Joint collars, yokes and knuckle bearings
    m[arm&(t>122)&((abs(z-213)<16)|(abs(z-435)<24)|(abs(z-507)<12)|(z<198))]='02'
    m[(~arm)&(z<276)&(t>112)]='07'
    m[(~arm)&(z<224)&(t>131)]='02'
    # Broad carbon shell panels follow the shoulder and iliac volumes;
    # constrain the high-luminance classification at their outer edges.
    cap=(x>82)&(x<165)&(z>187)&(z<315)
    ilium=((z-254)/62)**2+((x-127)/49)**2
    m[(~arm)&(z<187)&(t>90)]='07'
    m[cap&((ilium<1.05)|((z<291)&(z>205)&(x>112)))]='03'
    m[(x<99)&(y>32)&(z<295)&(z>195)&(t<140)]='03'
    m[(x>85)&(x<168)&(z>301)&(z<331)&(t>104)]='07'
    m[(x>143)&(z>635)&(t>124)]='07'
    m[(x>147)&(z>635)&(z<737)&(((y-11)/62)**2+((z-687)/47)**2<1.08)]='03'
    m[(x>163)&(z>662)&(z<724)&(abs(y-10)<65)]='03'
    m[arm&(z<186)]='03'
    m[arm&(z<130)&(t>146)]='02'
    m[arm&(abs(z-190)<8)&(t>94)]='02'
    # Follow the projecting ribbons to their curved pelvic insertion. Ambient
    # occlusion lowers the source luminance where two bundles cross each other.
    rise=np.interp(z,[150,180,205,255,310,365,440,510,580,635,705,746],
                     [54,82,101,126,130,125,103,101,147,130,76,49])
    priority=smooth(-y-(rise-.0027*x*x),-30,-3)
    belly=(~arm)&(y<-29)&(z>173+.0028*x*x)&(z<705)&(x<126)&(ilium>1.06)
    ventral=belly&(t>109.-38.*priority)
    m[ventral]='11'
    m[ventral&(t>139)]='13'
    m[ventral&(z>480)&(x<10)]='07'
    m[(z>748)&(x<21)]='03'
    m[(t<23)&(m!='03')]='05'
    return m

def weights(v,head=False):
    # World X>0 is the robot's left. The clavicle bridges the shoulder
    # girdle to the spine and the axilla blends to the upper arm.
    px,y,z=v.T; x=np.abs(px)
    if head:
        alpha=smooth(z,837,888)
        # Keep the jaw on the skull when nodding.
        alpha=1.-(1-alpha)*(1.-smooth(-y,45,72))
        return {'neck':1-alpha,'head':alpha}
    pelvis=1-smooth(z,259,405)
    rib=smooth(z,427,543)
    neck=smooth(z,758,819)
    inside=np.interp(z,[0,270,330,410,460,506,550,575,599,655,700,740,800],[181,192,180,155,136,132,136,143,143,127,114,113,112])
    widen=4.+smooth(z,592,654)*23.
    # The articulation is below the clavicle. At the crown the humeral socket
    # must move with the girdle, not be pulled apart by humerus pitch.
    widen+=smooth(z,611,680)*17.
    a=smooth(x-inside,-widen,widen)*(1.-smooth(z,664,757))
    girdle=smooth(x,56,137)*smooth(z,580,694)*(1-a)
    torso=1.-a-girdle
    result={'pelvis':torso*pelvis,'lumbar':torso*(1-rib-pelvis),'thorax':torso*(rib-neck),'neck':torso*neck}
    elbow=smooth(z+.16*(x-217),365,521)
    hand=1-smooth(z-.16*(x-258),201,238)
    twist=smooth(z,247,399)
    for side,test in [('L',px>0),('R',px<=0)]:
        arm=a*test;fore=arm*(1.-elbow-hand)
        result.update({'clavicle.'+side:girdle*test,'upper_arm.'+side:arm*elbow,
                       'forearm.'+side:fore*twist,'forearm_roll.'+side:fore*(1.-twist),'hand.'+side:arm*hand})
    return result
def quantize(w,scale=512):
    levels=np.rint(w*scale).astype('i')
    levels[np.arange(len(w)),w.argmax(1)]+=scale-levels.sum(1)
    assert levels.min()>=0 and np.all(levels.sum(1)==scale)
    return (levels/scale).astype('f')

def pack_weights(v,head):
    result=weights(v,head)
    w=np.stack(list(result.values()),axis=1).astype('f')
    assert w.min()>-1.e-6 and abs(w.sum(1)-1).max()<1e-5
    w[w<.0002]=0;w/=w.sum(1)[:,None]
    assert ((w>0).sum(1)<=4).all()
    return np.array(list(result)),w
def construct(i):
    src=np.load(C/f'weld{i}.npz')
    v,f,uv,tone=[src[n] for n in ['v','f','uv','tone']]
    if i:
        reg=np.load(C/'reg.npz')
        v=(v*reg['scale']+reg['translation']).astype('f')
    v,f,uv,tone=section(v*1000.,f,uv,tone,824.4 if i else 829.6,1 if i else -1)
    x,y,z=v.T
    if i:
        k=1-smooth(z,832,875)
        x*=1+.112*k
        y+=k*(14.+.18*(y+2.))
    else:
        k=smooth(z,768,829)
        x*=1-.214*k
        y+=k*(-14.-.23*(y-26.))
    adj=adjacency(v,f)
    flat=features(v,f,tone,adj)
    # Taubin pairs avoid shrinking the silhouette when suppressing scan chatter.
    for _ in range(3 if not i else 5):
        v+=.46*(adj@v-v)
        v-=.425*(adj@v-v)
    q=v[f].mean(1)
    x,y,z=q.T;x=np.abs(x)
    mat=head_mats(x,y,z,flat,tone) if i else body_mats(x,y,z,flat)
    # Majority on the shared surface, with an exception for fine face seals.
    labels=np.unique(mat)
    strength=np.full(len(mat),-.1,'f')
    best=mat.copy()
    degree=np.maximum(1,np.bincount(f.ravel()))
    for label in labels:
        vote=np.bincount(f[mat==label].ravel(),minlength=len(v)).astype('f')/degree
        vote=.52*vote+.48*(adj@vote)
        score=vote[f].mean(1)
        take=score>strength
        best[take]=label;strength[take]=score[take]
    if i:
        detail=(mat=='05')&(y<-85)&(z>891)&(z<976)
        best[detail]=mat[detail]
    mat=best
    names,w=pack_weights(v,i)
    types,ids=np.unique(mat,return_inverse=True)
    print(i,len(v),len(f),dict(zip(types,np.bincount(ids))),names,flush=True)
    np.savez(C/f'part{i}.npz',v=v,f=f,uv=uv,types=types,ids=ids.astype('i'),bones=names,w=w,tone=flat)
if __name__=='__main__':
    for i in range(2):construct(i)
