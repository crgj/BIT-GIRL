"""Fit composite caps and swaged terminals in rest space. Read-only source caches."""
import numpy as np
from scipy.spatial import ConvexHull,cKDTree
from scipy.interpolate import CubicSpline
from scipy.optimize import linear_sum_assignment
from scipy.ndimage import map_coordinates, gaussian_filter1d, maximum_filter1d
from filaments import FRONT,BACK,ARM
from fit import C,adjacency,smooth
from contour import thorax,cap_margin
from raster import raster
from insignia import stamp

def cap(v,sign):
    # Fit a single closed convex fairing over the imported shoulder's exposed ribs.
    x,y,z=v.T
    mask=(sign*x>139)&(cap_margin(v)>3.)&(abs(y-14)<72.)
    cloud=v[mask].astype(float)
    h=ConvexHull(cloud)
    normal,offset=h.equations[:,:3],h.equations[:,3]
    centre=np.array([173.*sign,14.,704.])
    gap=-offset-normal@centre
    assert min(gap)>0
    t=np.arange(13500)+.5
    w=2.*t/len(t)-1
    theta=np.pi*(3.-np.sqrt(5.))*t
    directions=np.c_[np.cos(theta)*np.sqrt(1.-w*w),np.sin(theta)*np.sqrt(1.-w*w),w]
    faces=ConvexHull(directions).simplices.copy()
    a,b,c=directions[faces].transpose(1,0,2)
    flip=np.sum(a*np.cross(b,c),axis=1)<0
    faces[flip]=faces[flip,::-1]
    dist=np.concatenate([1./np.max(chunk@(normal/gap[:,None]).T,axis=1) for chunk in np.array_split(directions,30)])
    outer=centre+directions*(dist[:,None]+3.35)
    adj=adjacency(outer,faces)
    for _ in range(23):outer=.48*outer+.52*(adj@outer)
    return outer.astype('f'),faces.astype('i')

def families():
    first=0
    for view,table in [(-1,FRONT),(1,BACK)]:
        for side in (-1,1):
            for number,(_,packets,count,guide) in enumerate(table+ARM):
                last=first+packets*count
                yield slice(first,last),view,side,number,number-len(table),packets
                first=last

class SeatMap:
    def __init__(self,v,faces,sign):
        self.v=v
        proj=np.column_stack((v[:,0]*2+660,1720-v[:,2]*2,sign*v[:,1])).astype('f')
        _,depth=raster(proj,faces,np.ones((len(faces),1),'uint8'),1320,1510)
        self.depth=depth
        h=map_coordinates(depth,[proj[:,1],proj[:,0]],order=1,mode='nearest')
        keep=(proj[:,2]>=h-.55)&(v[:,2]>168)&(v[:,2]<813)&(h>-90)
        # Caps are uninterrupted. Both the inboard shoulder lip and the forearm cuff get clearance.
        keep&=~((np.abs(v[:,0])>124)&(v[:,2]>622))
        keep&=~((np.abs(v[:,0])>177)&((abs(v[:,2]-247)<15)|(abs(v[:,2]-506)<13)))
        self.ids=np.flatnonzero(keep)
        self.tree=cKDTree(v[self.ids][:,[0,2]])
        self.busy=[]
    def choose(self,goal,aim,central):
        k=self.tree.query(goal[[0,2]],k=160)[1]
        indices=self.ids[k]
        candidates=self.v[indices].astype(float)
        delta=candidates-goal
        score=delta[:,0]**2+delta[:,2]**2+.041*delta[:,1]**2
        # Prefer a shallow approach and avoid placing neighbouring cartridges on one another.
        if self.busy:
            dist=cKDTree(self.busy).query(candidates)[0]
            score+=np.maximum((7.4 if central else 11.8)-dist,0.)**2*7.
        score+=.06*np.maximum(np.abs(aim[1]-candidates[:,1])-15.,0.)**2
        pick=indices[np.argmin(score)]
        self.busy.append(self.v[pick])
        return pick

def hex_grid(n):
    xy=np.array([(i+.5*(j%2),j*np.sqrt(.75)) for i in range(-8,9) for j in range(-8,9)])
    return xy[np.argsort(np.sum(xy**2,1))[:n]]*.535

def fit_end(lines,gauge,site,view,central):
    outward=np.array([0.,view,0.])
    keep=9
    aim=lines[:,keep].mean(0)
    axis=aim-site
    span=max(2,np.linalg.norm(axis[[0,2]]))
    axis[1]=view*np.clip(view*axis[1],.05*span,.82*span)
    axis=axis/np.linalg.norm(axis)
    u=np.cross(outward,axis);u/=np.linalg.norm(u)
    b=np.cross(axis,u)
    lattice=hex_grid(len(lines))
    radius=np.linalg.norm(lattice,axis=1).max()+.345
    centre=site+outward*(radius+.42)
    length=4.35 if central else 5.85
    coords=np.stack([u,b],axis=1)
    start=centre-axis*.55
    local=(lines[:,5]-start)@coords
    ids=linear_sum_assignment(np.linalg.norm(local[:,None]-lattice[None],axis=2))[1]
    ports=start+lattice[ids]@coords.T
    # Swage the last few millimetres to parallel paths inside a common ferrule.
    gauge[:,:3]=np.minimum(gauge[:,:3],.228)
    line_start=ports+(length+1.15)*axis
    lines[:,0]=ports
    lines[:,1]=ports+axis*(length-.65)
    lines[:,2]=line_start
    # Hermite continuation, with a common tangent at the strain relief.
    chord=np.linalg.norm(lines[:,keep]-line_start,axis=1,keepdims=True)
    slope=(lines[:,keep+1]-lines[:,keep-1])*.5*(keep-2)
    for t in range(3,keep):
        q=(t-2)/(keep-2)
        lines[:,t]=(1.-3*q*q+2*q**3)*line_start+(3*q*q-2*q**3)*lines[:,keep]+q*(1-q)**2*axis*chord+q*q*(q-1)*slope
    return np.r_[centre,axis,radius,length,view]

def main():
    source=np.load(C/'body_v3.npz')
    v=thorax(source['v'])
    detail=np.load(C/'detail.npz')
    paths=thorax(detail['fibres'])
    gauge=detail['gauge'].copy()
    payload={}
    for sign,side in [(1,'L'),(-1,'R')]:
        p,f=cap(v,sign)
        payload[side+'_v'],payload[side+'_f']=p,f
    payload['stamp'],payload['tri']=stamp(False,p,f)
    maps={s:SeatMap(v,source['f'],s) for s in [-1,1]}
    anchors=[];ports=[];metadata=[]
    assign=np.full((len(paths),2),-1,dtype='i')
    for group,view,side,no,arm,count in families():
        piece=paths[group]
        if arm in [0,1]:
            # Trim the paths under the solid shoulder lip. Run from the exposed upper arm only.
            curve=piece.mean(0)
            s=np.interp(615.,curve[::-1,2],np.arange(60)[::-1])
            piece[:]=CubicSpline(np.arange(60),piece,axis=1)(np.linspace(s,59,60))
        for end,step in enumerate([1,-1]):
            arr=piece[:,::step,:]
            radii=gauge[group,::step]
            central=view==-1 and no<8 and end==0
            goal=arr[:,0].mean(0)
            if central:
                goal[0]=side*(8.25+.6*abs(no-3.5))
                goal[2]=610.+(3.5-no)*8.15
                # Spread the entry stations of the original fan along the sternum.
                # Keep the outer insertion while preserving each filament's fine variation.
                delta=goal[2]-arr[:,0,2].mean()
                taper=1.-smooth(np.linspace(0.,1.,60),.015,.738)
                dz=delta*taper
                z=arr[:,:,2].copy()
                arr[:,:,2]+=dz
                curvature=np.clip((z-602.)*.017,-1.2,1.15)
                arr[:,:,1]+=dz*(curvature+.0085*dz)
                # Match the old depth envelope where the shifted guide passes over the ribs.
                proj=arr[:,:,:2].copy()
                proj[:,:,0]=arr[:,:,0]*2+660
                proj[:,:,1]=1720-arr[:,:,2]*2
                depth=map_coordinates(maps[view].depth,[proj[:,:,1],proj[:,:,0]],order=1,mode='nearest')
                deficit=np.maximum(0.,depth+arr[:,:,1]+1.)
                arr[:,:,1]-=gaussian_filter1d(maximum_filter1d(deficit,7,axis=1),2,axis=1)*taper
                if no>=5:
                    # Keep a tensioned span across the void below the thoracic arch.
                    # Use a smooth support envelope shared across the packet, not individual gaps.
                    centre=arr[:,:,1].mean(0)
                    station=np.arange(arr.shape[1])
                    chord=np.interp(station,[14,52],centre[[14,52]])
                    low=np.minimum(centre,chord)
                    floor=gaussian_filter1d(low,3.8)
                    window=smooth(station,8.,19.)*(1.-smooth(station,46.,54.))
                    arr[:,:,1]+=window*(floor-centre)
                    # Remove depth spikes within the shared fan while preserving fine separation.
                    fine=arr[:,:,1]-arr[:,:,1].mean(0)
                    arr[:,:,1]+=.52*window*(gaussian_filter1d(fine,4.,axis=1)-fine)
            if arm in [2,3] and end==1:
                goal[2]=266.
                goal[0]=side*(244. if arm==2 else 262.)
            if arm in [0,1] and end==0:goal[2]=613.
            if view==-1 and no==10 and not end:goal[2]=563.
            index=maps[view].choose(goal,arr[:,9].mean(0),central)
            assign[group,end]=len(ports)
            ports.append(fit_end(arr,radii,v[index],view,central))
            anchors.append(index);metadata.append([view,side,no,end,count])
    assert np.all(assign>=0) and len(ports)==120
    np.savez(C/'sockets.npz',lines=paths,gauge=gauge,anchors=anchors,ports=ports,groups=assign,meta=metadata,**payload)
    print('Sockets, ends, anchor positions',len(ports),assign.size,len(set(anchors)))
    print('Terminal pitch',np.percentile(cKDTree(np.array(ports)[:,:3]).query(np.array(ports)[:,:3],k=2)[0][:,1],[0,5,50]))
if __name__=='__main__':main()
