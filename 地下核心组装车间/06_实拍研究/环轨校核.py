"""B4-01 optical-preload shot. All lengths mm. Kinematic layout study only.
Run with Python, scipy, numpy. Output is an art department audit, not a robot program.
Standard DH as published by Universal Robots. Only approximate envelopes are checked.
"""
from pathlib import Path
import numpy as np, json
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
root=Path(__file__).resolve().parent
P=np.array
d=P([162.5,0,0,133.3,99.7,99.6])
a=P([0,-425,-392.2,0,0,0])
al=P([np.pi/2,0,0,np.pi/2,-np.pi/2,0])
lim=np.deg2rad([360,360,160,360,360,360])
H=980. # nominal carrier top. Common powered subframe lifts as one.
r0=920.
base=P([r0*np.cos(np.pi/6),-r0*np.sin(np.pi/6),2460.])
def yaw(deg):
    return Rotation.from_euler('z',deg,degrees=True).as_matrix()
tool=145.
tcp=P([160.,-140.,H+800])
z=P([-.8,.6,0.])
x=P([0.,0.,1.])
R0=np.column_stack([x,np.cross(z,x),z])
# layout: Y towards rear, Z up. Fixture, partially assembled workpiece, visual stand.
moved=[
 ('carrier',[-450,-300,H-85],[450,300,H]),
 ('pelvis',[-178,-105,H+300],[178,105,H+440]),
 ('trunk',[-174,-114,H+360],[174,100,H+830]),
 ('head',[-102,-118,H+830],[102,97,H+1160]),
 ('backstay',[-84,140,H],[84,265,H+760]),
 ('sacral',[-75,82,H+330],[75,154,H+410]),
 ('dorsal',[-66,85,H+640],[66,150,H+710]),
 ('left_hand',[-307,-166,H+80],[-205,-46,H+270]),
 ('right_hand',[205,-166,H+80],[307,-46,H+270]),
 ('arm_R',[170,-100,H+465],[288,77,H+845]),
 ('arm_L',[-288,-100,H+465],[-170,77,H+845]),
 ('forearm_R',[192,-140,H+225],[313,26,H+490]),
 ('forearm_L',[-313,-140,H+225],[-192,26,H+490])]
fixed=[('stand',[-809,-565,H-115],[-620,-383,H+1020]),
 ('camera',[-650,-531,H+790],[-478,-358,H+910]),
 # parked feed/return cassettes, two banks of monitors, slim upright task lights
 ('feed',[-1170,-325,H-110],[-655,315,H+390]),
 ('return',[655,-325,H-110],[1170,315,H+390]),
 *((f'screen{side}_{i}',[side*1440-145,y-223,1290],[side*1440+145,y+223,1820])
   for side in [-1,1] for i,y in enumerate((-540,80,700))),
 *((f'light{side}_{i}',[side*1240-24,y-24,H-110],[side*1240+24,y+24,2110])
   for side in [-1,1] for i,y in enumerate((-830,-215,390,980))),
 ('frame',[-1180,-1460,0],[1180,860,H-116])] # bounding box incl underframe
inner=P([[-2000,-2800,0],[2000,2200,3000]]) # room used as perimeter. No local guard.
def fk(q):
    M=np.eye(4);M[:3,:3]=np.diag([1,-1,-1]);M[:3,3]=base; pts=[base]
    for c,s,A,D,b in zip(np.cos(q),np.sin(q),a,d,al):
        cb=np.cos(b);sb=np.sin(b)
        M=M@P([[c,-s*cb,s*sb,A*c],[s,c*cb,-c*sb,A*s],[0,sb,cb,D],[0,0,0,1]])
        pts.append(M[:3,3].copy())
    pts.append(M[:3,3]+M[:3,2]*tool)
    return P(pts),M[:3,:3]
def residual(q,p):
    pts,R=fk(q)
    return np.r_[(pts[-1]-p)/100., Rotation.from_matrix(R.T@R0).as_rotvec()]
def solve(q,p):
    res=least_squares(residual,q,args=(p,),bounds=(-lim,lim),ftol=1e-11,gtol=1e-11,xtol=1e-11,max_nfev=110)
    if np.linalg.norm(res.fun)>1e-6:return None
    return res.x
def gap(q,offset=0,fulltip=False,deg=0,park=False):
    pts,R=fk(q);spheres=[]
    pts=pts@yaw(deg).T
    R=yaw(deg)@R
    # Segment-enclosing spheres cover the straight lines between DH origins.
    for i,r in enumerate((85.,74.,68.,60.,56.,47.,23.)):
        start,end=pts[i:i+2]
        # shorten the tip proxy on the working gripper for its intentional contact zone
        if i==6 and not fulltip:end=end-R[:,2]*42.
        n=max(1,int(np.ceil(np.linalg.norm(end-start)/10)))
        for v in np.linspace(start,end,n+1):
            spheres.append([*v,r+5.,i])
    A=P(spheres);xyz=A[:,:3];r=A[:,3];idx=A[:,4]
    gaps={'room':(np.minimum(xyz-inner[0],inner[1]-xyz).min(axis=1)-r).min()}
    gaps['top']=float(np.min(2460.-xyz[idx>0,2]-r[idx>0]))
    for name,lo,hi in fixed+moved:
        if park and name in ('camera','stand'):
            hi=P(hi)-[0,0,490]
            if name=='camera':lo=P(lo)-[0,0,490]
        shift=P([0,offset if name in {t[0] for t in moved} else 0,0])
        outside=np.maximum(np.maximum(P(lo)+shift-xyz,xyz-P(hi)-shift),0.)
        dist=np.linalg.norm(outside,axis=1)-r
        gaps[name]=dist.min()
    return float(min(gaps.values())),min(gaps,key=gaps.get)
def audit():
    rng=np.random.default_rng(91)
    paths=[];keys=set()
    # Start from a point 300 mm before the clevis, then approach on axis.
    for trial in range(60):
        q=solve(rng.uniform(-.85*lim,.85*lim),tcp-300*z)
        if q is None:continue
        q=np.arctan2(np.sin(q),np.cos(q));key=tuple(q.round(3))
        if key in keys:continue
        keys.add(key)
        pose=[];clear=[]
        for s in range(300,-1,-5):
            nxt=solve(q,tcp-s*z)
            if nxt is None or max(abs(nxt-q))>0.15:break
            q=nxt;pose.append(q);clear.append(gap(q))
        if len(pose)!=61:continue
        travel=[gap(pose[0],dy,True) for dy in range(-900,1,10)]
        score=min(g for g,_ in clear+travel)
        around=[gap(pose[0],fulltip=True,deg=deg,park=True) for deg in range(0,361,5)]
        score=min(score,min(around)[0])
        pts=fk(pose[-1])[0]
        print('candidate gap / narrowest box / elbow / angle',round(score,2),min(clear)[1],pts[2].round(),np.rad2deg(pose[-1]).round())
        paths.append((score,pose,clear,travel,around))
    score,pose,clear,travel,around=max(paths,key=lambda t:round(t[0],3)+.001*float(min(t[4])[0])-.0001*np.linalg.norm(fk(t[1][-1])[0][2,:2]-base[:2]))
    print('swivel',min(around))
    assert len(clear)==61 and len(travel)==91 and score>0
    # Continuous axis-aligned sweep of moving boxes vs fixed fixtures.
    sep=[]
    for m,mlo,mhi in moved:
        for f,flo,fhi in fixed:
            if f=='frame':continue # support/slide interface intentionally excluded
            diff=np.maximum(np.maximum(P(mlo)+[0,-900,0]-P(fhi),P(flo)-P(mhi)),0)
            sep.append((float(np.linalg.norm(diff)),m,f))
    assert min(sep)[0]>0
    print("shuttle",min(travel),"stationary",min(sep))
    hand_gap=min(v[1][2] for v in moved if 'hand' in v[0])-H
    pelvis_gap=next(v[1][2] for v in moved if v[0]=='pelvis')-H
    info=dict(table_height=H,hand_gap=hand_gap,pelvis_gap=pelvis_gap,base=base.tolist(),tcp=tcp.tolist(),axis=z.tolist(),tool=tool,min_proxy_gap=min(clear)[0],poses=len(pose),travel_points=len(travel),
        transfer_gap=min(travel)[0],transfer_limit=min(travel)[1],moving_to_fixed=min(sep),
        limiting_box=min(clear)[1],elbow_range_deg=np.rad2deg([min(p[2] for p in pose),max(p[2] for p in pose)]).tolist(),
        max_step_deg=float(np.max(abs(np.diff(np.rad2deg(pose),axis=0)))),
        max_position_error_mm=max(float(np.linalg.norm(fk(q)[0][-1]-(tcp-s*z))) for q,s in zip(pose,range(300,-1,-5))),
        max_orientation_error_rad=max(float(Rotation.from_matrix(fk(q)[1].T@R0).magnitude()) for q in pose),
        points_mm=np.round(fk(pose[-1])[0],3).tolist(),approach_points_mm=np.round(fk(pose[0])[0],3).tolist())
    info['short_retraction_check']=min((gap(pose[28],dy,True)[0],dy,gap(pose[28],dy,True)[1]) for dy in range(-900,1,10))
    angles=list(range(361))
    orbit=[gap(pose[0],fulltip=True,deg=ang,park=True) for ang in angles]
    unparked=[gap(pose[0],fulltip=True,deg=ang,park=False) for ang in angles]
    assert min(orbit)[0]>0
    info['track']=dict(radius=r0,flange_height=base[2],index_samples=len(angles),degrees=360,parked_camera_drop=490,
        parked_minimum=min(orbit),raised_minimum=min(unparked),
        raised_conflict_angles=[i for i,(g,_) in enumerate(unparked) if g<=0])
    # Store only assembly-space illustration geometry, never executable joint commands.
    route=[]
    for k,q in enumerate(pose):
        pts=fk(q)[0].round(3)
        route.append(dict(distance=300-k*5,xyz=pts.tolist(),gap=round(clear[k][0],2)))
    short=[gap(pose[28],dy,True) for dy in range(0,-901,-10)]
    dashboard=dict(path=route,boxes=moved,static=fixed[:-1],revolve=[round(i[0],3) for i in orbit],raised=[round(i[0],3) for i in unparked],
        shuttle=[round(g[0],2) for g in travel[::-1]],short=[round(g[0],2) for g in short])
    (root/'轨迹采样.json').write_text(json.dumps(dashboard,ensure_ascii=False),encoding='utf8')
    print(info)
    (root/'肩部校核.json').write_text(json.dumps(info,indent=2),encoding='utf8')
if __name__=='__main__':audit()
