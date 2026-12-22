"""Material partitions on the imported single shell, and section-fitted optical collars."""
import numpy as np
from fit import pack_weights,quantize

def finish_fields(mesh,v,f,codes,head):
    """Diffuse the resin fraction in triangle adjacency, keeping UV cuts out of the stencil."""
    ids=f.ravel()
    white=np.isin(codes,['02','07','11','13','14','PF']).astype('f')
    # Restrict averages to incident faces; nearby separate parts never exchange weights.
    inv=1/np.maximum(np.bincount(ids,minlength=len(v)),1)
    for _ in range(4 if head else 3):
        field=np.bincount(ids,np.repeat(white,3),minlength=len(v))*inv
        white=field[f].mean(axis=1)
    if not head:
        from contour import carbon_patch
        field[carbon_patch(v)]=0.
    vals=np.clip(field,0,1).astype('f')
    for key,mask in [('ResinField',vals),('CarbonField',1.-vals)]:
        mesh.attributes.new(key,'FLOAT','POINT').data.foreach_set('value',mask)
    print('Mixed finish',mesh.name,np.mean((vals>.1)&(vals<.9)),flush=True)

def surfaces(data,head):
    keys=data['types']
    idx=data['ids'].copy()
    x,y,z=data['v'][data['f']].mean(1).T
    x=np.abs(x)
    def assign(sel,label):
        idx[sel]=int(np.flatnonzero(keys==label)[0])
    if head:
        # The exposed machinery stays graphite at the occiput and the bearing plate.
        assign((y>-17)&(z>898)&(z<1069)&(x<67)&(data['tone']<160),'03')
        assign((x<65)&(z<888)&(y>-30),'04')
        # Graphite bearing train behind the ear; the bright retaining ring is its own part.
        rear=((y-6.)/45.)**2+((z-979.)/85.)**2
        ear=np.hypot(y+25.,z-936.6)
        assign((rear<1.)&(x>43)&(ear>23)&(y>-27)&(z>896)&(keys[idx]!='PF'),'04')
        # Parameterise the bearing and pivot bosses about their own centres in source space.
        hub=np.hypot(y+24.,z-1011.)
        rim=np.hypot((y-63.5)*1.04,z-1032.)
        assign((x>43)&((hub<19.0)|(rim<15.6)),'04')
        assign((x>36)&(y>-22)&(y<25)&(z>885)&(z<902),'04')
        assign((x>52)&(ear<27.8),'04')
        assign((x>52)&(ear<23.6),'07')
        assign((x>52)&(ear<=15.8),'03')
        return idx
    limb=(x>182)
    assign(limb&((abs(z-206)<10.8)|(abs(z-246)<11)),'07')
    assign(limb&(z>=224)&(z<238),'03')
    # Use the centre and slope of the humeral joint to avoid atlas gaps across the cap.
    cap=(x>143)&(z>622)&(z<750)
    shell=((y-10)/58.5)**2+((z-688)/46.)**2
    assign(cap&(shell<1.08)&(x>151),'03')
    assign(cap&(shell>=1.08)&(shell<1.31)&(x>151),'07')
    assign((x>154)&(z>664)&(z<716)&(abs(y-10)<65),'03')
    # The arc follows the moulded top of the carbon window rather than the bright line in the baked texture.
    edge=724.5-.0017*(y-10)**2-.005*(x-190)**2
    assign((x>158)&(z>=708)&(z<edge)&(abs(y-10)<62),'03')
    assign((x>158)&(z>=edge)&(z<742)&(abs(y-10)<62),'07')
    assign((z>702)&(z<755)&(x>98)&(x<155)&(data['tone']>93),'07')
    hip=((x-116)/50.)**2+((z-248)/61.)**2
    assign((y>15)&(x>40)&(z>175)&(z<325)&((((x-99)/57)**2+((z-249)/65)**2)<.99),'03')
    assign((x>75)&(x<170)&(hip<.99)&(z>192)&(y<25),'03')
    assign((x>72)&(x<162)&(z>277)&(z<321)&(hip>1.0)&(data['tone']>75),'07')
    assign((x>84)&(x<164)&(z>222)&(z<285)&(hip<1.44),'03')
    assign((x>95)&(x<163)&(z>281)&(z<310)&(hip>=1.0),'07')
    assign((z<178)&(x<172)&(y<15),'07')
    assign((z>740)&(z<818)&(x>20)&(x<68)&(data['tone']>123),'07')
    return idx

def bands(vertices,mesh,skin,finish):
    parts=[];quads=[];labels=[];total=0
    def lathe(origin,u,v,axis,rx,ry,profile,n,material):
        nonlocal total
        theta=np.arange(n)*np.pi*2/n
        pts=np.stack([origin+(rx+r)*np.cos(theta)[:,None]*u+(ry+r)*np.sin(theta)[:,None]*v+h*axis for h,r in profile])
        ids=np.arange(len(profile)*n).reshape(-1,n)+total
        sweep=np.roll(ids,-1,1)
        f=np.stack([ids,sweep,np.roll(sweep,-1,0),np.roll(ids,-1,0)],2).reshape(-1,4)
        parts.append(pts.reshape(-1,3));quads.append(f)
        labels.append(np.full(len(f),material))
        total+=ids.size
    # Derive each cuff independently, including manufacturing offsets present in the import.
    for sign in (-1,1):
        for z,half in ((205.4,8.0),(246.8,9.7),(506.,6.2)):
            test=(vertices[:,0]*sign>=(179 if z<300 else 152))&(abs(vertices[:,2]-z)<half)
            q=vertices[test,:2]
            lo,hi=np.percentile(q,[.1,99.9],axis=0)
            center=np.r_[(lo+hi)/2,z]
            a,b=(hi-lo)*.5
            side=np.array([1.,0,0]);along=np.array([0,1.,0])
            normal=np.array([0,0,1.])
            profile=[(-half,-1.95),(-half,.86),(-half+.7,1.62),(-half+1.6,1.96),
                    (half-1.6,1.96),(half-.7,1.62),(half,.86),(half,-1.95)]
            lathe(center,side,along,normal,a,b,profile,120,0)
            for h in [-half+1.6,half-1.6]:
                lathe(center,side,along,normal,a,b,[(h-.45,1.8),(h-.2,2.1),(h+.2,2.1),(h+.45,1.8)],120,1)
            for th in np.linspace(0,2*np.pi,10,endpoint=False):
                radial=side*np.cos(th)+along*np.sin(th)
                pivot=center+(a+1.89)*side*np.cos(th)+(b+1.89)*along*np.sin(th)
                tangent=np.cross(normal,radial)
                lathe(pivot,tangent,normal,radial,1.4,1.4,[(-.3,-1.35),(-.3,.25),(.15,.25),(.46,-.05),(.49,-1.35)],16,2)
                lathe(pivot,tangent,normal,radial,.66,.66,[(.36,-.63),(.36,.02),(.55,.0),(.55,-.63)],6,3)
    v=np.vstack(parts)
    ob=mesh('腕肘 | 光学箍与嵌件',finish,v,np.vstack(quads),['07','21','06','02'],np.concatenate(labels))
    names,w=pack_weights(v,False)
    skin(ob,names,quantize(w))
    ob['cuffs']=6
    ob['inserts']=60
    ob['sockets']=2
