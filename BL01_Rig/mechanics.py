"""Millimetre geometry of the replaceable hand cartridges and posterior retaining screws."""
import numpy as np

# Longitudinal stations at articulations, from palm to tip. X is outward, -Y is anterior.
CHAINS={
 'index': (9.35,[(266.7,-31.4,108),(264,-35.5,68),(253,-37,43),(239,-36,22)]),
 'middle':(9.7,[(270.5,-9.6,105),(265,-11,60.5),(252,-10.5,30),(234,-9,7)]),
 'ring':  (9.0,[(269.5,12,106),(262,13.6,64),(248,15,36),(230,17.3,15)]),
 'little':(7.8,[(268.3,33.7,110),(259,37.5,76),(243,39.5,52),(226,39,34)]),
 'thumb': (9.7,[(246,-19,169),(224,-41,142),(208,-50.5,112),(201,-51,86)])}
MATERIALS=['03','04','05','06','14','17','18']
def make_bones(bone,side,sign):
    for name,(_,points) in CHAINS.items():
        chain=np.array(points)*[sign,1,1]
        parent='hand.'+side
        for i,(start,end) in enumerate(zip(chain,chain[1:]),1):
            label=f'{name}.{i:02}.{side}'
            b=bone(label,tuple(start),tuple(end),parent)
            b.align_roll((.6 if name=='thumb' else 0.,float(sign),0.))
            parent=label

def unit(v):return v/np.linalg.norm(v)

class Assembly:
    def __init__(self):
        self.positions=[];self.faces=[];self.slots=[];self.owners=[]
        self.start=0;self.owner=0
    def loft(self,points,material,wrap=False):
        rows,n=points.shape[:2]
        indices=np.arange(rows*n).reshape(rows,n)+self.start
        sweep=np.roll(indices,-1,1)
        quads=np.stack([indices,sweep,np.roll(sweep,-1,0),np.roll(indices,-1,0)],axis=-1)
        if not wrap:quads=quads[:-1]
        quads=quads.reshape(-1,4)
        self.positions.append(points.reshape(-1,3))
        self.faces.append(quads)
        self.slots.append(np.full(len(quads),MATERIALS.index(material),'i'))
        self.owners.append(np.full(rows*n,self.owner,'i'))
        self.start+=rows*n
    def turn(self,start,direction,profile,mat,n=28,aspect=1.,full=True):
        axis=unit(np.array(direction,dtype=float))
        base=np.array([1.,0.,0.]) if abs(axis[0])<.9 else np.array([0.,1.,0.])
        u=unit(base-axis*np.dot(axis,base))
        v=np.cross(axis,u)
        angle=np.arange(n)[:,None]*np.pi*2/n
        circle=aspect*u*np.cos(angle)+v*np.sin(angle)
        self.loft(np.stack([np.array(start)+axis*h+circle*r for h,r in profile]),mat,full)
    def cable(self,path,r,material):
        axis=np.gradient(path,axis=0)
        axis/=np.linalg.norm(axis,axis=1,keepdims=True)
        u=np.cross(axis,[0.,1.,0.]);u/=np.linalg.norm(u,axis=1,keepdims=True)
        v=np.cross(axis,u)
        a=np.arange(12)[None,:,None]*np.pi/6
        self.loft(path[:,None,:]+r*(np.cos(a)*u[:,None,:]+np.sin(a)*v[:,None,:]),material)
    def bolt(self,origin,axis,rad):
        self.turn(origin,axis,[(-rad,.15),(-rad,rad),(.08,rad),(.42,.78*rad),(.42,.1)],'17',20)
        self.turn(origin,axis,[(.4,.05),(.4,.47*rad),(.49,.44*rad),(.49,.05)],'05',6)
    def arrays(self,sign=1):
        v=np.vstack(self.positions)*[sign,1,1]
        f=np.vstack(self.faces)
        if sign<0:f=f[:,::-1].copy()
        return v,f,MATERIALS,np.concatenate(self.slots)

def palm(g):
    # A flattened, arched metacarpal shell. Its dorsal surface flutes around four cable routes.
    levels=np.array([[105.8,265,0,.07,30],[108.,265,0,7.,37.8],[110,265,0,11.6,40.5],
        [114,265,0,13.6,40.5],[133,264,.6,16.,37.5],[154,261,1.,18.,33.3],
        [172,259,1.,19.2,30.5],[186,259,1.3,19.,26.8],[195,259,1.3,18.2,25.3],
        [204,259,1.3,18.,24.],[208,259,1.,13.,20.],[208.3,259,1.,.07,.07]])
    z=np.unique(np.r_[levels[:,0],np.linspace(105.8,208,61)])
    cx,cy,h,w=[np.interp(z,levels[:,0],col)[:,None] for col in levels.T[1:]]
    a=np.arange(96)[None,:]*np.pi/48
    # Round superellipse at the wrist blending into a shallow palm arch.
    def flat(t):return np.sign(t)*abs(t)**.73
    y=flat(np.sin(a))
    dorsal=np.maximum(np.cos(a),0.)
    grooves=np.cos(y*np.pi*3.9)*np.sin(np.pi*(z[:,None]-102)/106)
    x=cx+h*flat(np.cos(a))-(y**2)*3.-.96*grooves*dorsal
    heights=z[:,None]+4.*y**2*np.clip((164-z[:,None])/50,0.,1.)
    g.loft(np.stack([x,cy+w*y,heights],axis=2),'03')
    g.turn([259,1.3,196],[0,0,1],[(-2,17.5),(-1,19.4),(5,20.4),(12,21),(13,17)],'04',64,1.)
    # Translucent rails over the two long margins and narrow, recessed dorsal tendons.
    for b in [-.94,-.52,0.,.52,.94]:
        t=np.linspace(0,1,33)
        yy=b*(26.+15.*t)
        zz=195.-t*(86.-abs(b)*5)
        hh=np.interp(zz,z,h[:,0])
        yymax=np.interp(zz,z,w[:,0])
        c=np.interp(zz,z,cx[:,0])
        dx=hh*np.maximum(1-abs(yy/yymax)**(2/.73),0)**(.73/2.)
        path=np.stack([c+dx-2.6*b*b,yy+1.,zz],1)
        g.cable(path,2.5 if abs(b)>.8 else .76,'14' if abs(b)>.8 else '17')
    # Thenar bearing anchored in the palm and opposed to the other digits.
    g.turn([246,-19,169],[.77,.33,.18],[(-10,1),(-9,9),(-4,14),(6,15.5),(11,12),(12,.1)],'04',36)
    g.turn([246,-19,169],[.77,.33,.18],[(-10.8,9),(-10.9,10),(-8,13),(-5,13.5),(-5,11)],'18')
    g.bolt(np.array([238.,-22.,167.]),[-.9,-.33,-.2],5.)

def segment(g,start,end,r,ordinal,thumb):
    axis=unit(end-start)
    length=np.linalg.norm(end-start)
    ref=np.array([.6 if thumb else 0.,1.,0.])
    axle=unit(ref-axis*np.dot(axis,ref))
    dorsal=unit(np.cross(axis,axle))
    owner=g.owner
    def radial(ax,profile,material,n=32):
        g.turn(start,ax,[(h*r,rad*r) for h,rad in profile],material,n)
    def inset(origin,direction,scale):
        g.turn(origin,direction,[(-.44,.05),(-.44,scale),(.06,scale),(.25,.78*scale),(.25,.05)],'06',18)
        g.turn(origin,direction,[(.2,.02),(.2,.48*scale),(.305,.42*scale),(.305,.02)],'05',6)
    # Rotating knuckle, fixed fork, two thrust washers and a captive transverse pin.
    radial(axle,[(-.52,.24),(-.52,.64),(-.44,.79),(-.37,.84),(.37,.84),(.44,.79),(.52,.64),(.52,.24)],'17')
    radial(axle,[(-.16,.8),(-.13,.854),(.13,.854),(.16,.8)],'05')
    radial(axis,[(.24,.12),(.25,.55),(.51,.727),(.7,.84),(.81,.82),(.83,.12)],'04')
    g.owner=0 if not ordinal else owner-1
    radial(axle,[(-.94,.005),(-.94,.186),(-.89,.231),(.89,.231),(.94,.186),(.94,.005)],'06')
    for s in (-1,1):
        a=s*axle
        radial(a,[(.522,.242),(.522,.60),(.538,.665),(.574,.665),(.58,.242)],'06')
        radial(a,[(.585,.276),(.585,.655),(.655,.74),(.756,.698),(.824,.50),(.824,.276)],'18')
        radial(a,[(.79,.235),(.808,.415),(.84,.447),(.887,.379),(.89,.235)],'04')
        radial(a,[(.872,.182),(.878,.315),(.914,.335),(.949,.29),(.949,.182)],'17')
        radial(a,[(.933,.013),(.933,.135),(.964,.133),(.964,.013)],'05',6)
        # The fork returns into the upstream cartridge. Stagger the screws on the bridge.
        path=np.linspace(start-axis*r*.18+a*r*.697,start-axis*r*.98+a*r*.431,11)
        g.cable(path,r*.152,'18')
    # A curved split guard on the extensor side leaves the dark central roller exposed.
    def panel(z0,z1,base,peak,arc,mat,az=0.):
        theta=np.linspace(az-arc,az+arc,17)[:,None]
        ray=dorsal*np.cos(theta)-axle*np.sin(theta)
        # Sweep four bevelled edges of a closed section around the hinge.
        section=[(z0,base),(z0,.45*base+.55*peak),(z0+.28,peak),
                 (z1-.28,peak),(z1,.45*base+.55*peak),(z1,base)]
        start_index=g.start
        g.loft(np.stack([start+axis*z+rho*ray for z,rho in section]),mat,True)
        ends=start_index+len(ray)*np.array([[0,1,2,5],[5,2,3,4]])
        g.faces.append(np.vstack([ends,ends[:,::-1]+len(ray)-1]))
        g.slots.append(np.full(4,MATERIALS.index(mat),'i'))
    # A thin continuous return on the inside of each curved shoe.
    for s in (-1,1):
        panel(-.68*r,.08*r,.694*r,.975*r,.366,'18',s*.57)
        normal=dorsal*np.cos(.54)-axle*s*np.sin(.54)
        inset(start-.286*r*axis+normal*.974*r,normal,r*.121)
    g.owner=owner
    radial(axis,[(.61,.65),(.62,.837),(.7,.91),(.817,.923),(.883,.86),(.883,.69)],'18')
    radial(axis,[(.881,.78),(.885,.855),(.921,.868),(.957,.847),(.958,.78)],'17')
    if ordinal<2:
        g.turn(start,axis,[(r*.63,.12*r),(r*.74,r*.792),(r*.97,r*.838),(length*.51,r*.823),
               (length-.91*r,r*.722),(length-.57*r,.639*r),(length-.47*r,.12*r)],'03',36)
        # Paired dorsal guides taper into their end collars.
        for s in (-1,1):
            t=np.linspace(0.,1.,15)[:,None]
            line=start+((1.-t)*.84*r+t*(length-.82*r))*axis
            line+=dorsal*(.737+.052*np.sin(t*np.pi)-.082*t)*r+s*axle*(.27-.068*t)*r
            g.cable(line,.057*r,'06')
        g.turn(start,axis,[(length-r,.644*r),(length-.95*r,.744*r),(length-.84*r,.772*r),
                           (length-.793*r,.647*r)],'17')
    else:
        g.turn(start,axis,[(.63*r,.08*r),(.66*r,.79*r),(.91*r,.83*r),(.63*length,.78*r),
              (length-4.8,.679*r),(length-1.83,.51*r),(length-.33,.29*r),(length,.013)],'03',36)
        panel(length-12.2,length-4.75,.58*r,.825*r,.828,'05',np.pi)
        for dz in (6.,7.7,9.4,11.1):
            panel(length-dz-.38,length-dz+.38,.791*r,.873*r,.68,'17',np.pi)
        panel(length-12.8,length-5.65,.61*r,.816*r,.57,'17')

def hands(mesh,skin,collection):
    for side,sign in (('L',1),('R',-1)):
        g=Assembly()
        palm(g)
        stations=[g.start]
        names=['hand.'+side]
        for name,(gauge,pts) in CHAINS.items():
            chain=np.array(pts,dtype=float)
            for i,(a,b) in enumerate(zip(chain,chain[1:])):
                g.owner=len(names)
                names.append(f'{name}.{i+1:02}.{side}')
                segment(g,a,b,gauge*[1.,.909,.841][i],i,name=='thumb')
                stations.append(g.start)
        ob=mesh('Hand.'+side+' | 掌弓与指链',collection,*g.arrays(sign))
        ids=np.repeat(np.arange(len(names),dtype='i'),np.diff([0]+stations))
        ob.data.attributes.new('Hinge','INT','POINT').data.foreach_set('value',ids)
        weights=np.eye(len(names),dtype='f')[np.concatenate(g.owners)]
        skin(ob,names,weights)

def dorsal(parts,mesh,skin,collection,weights):
    g=Assembly()
    for z,y,length in parts:
        # Slight slope of the spine is shared by the two staggered stud seats.
        for sign in (-1.,1.):
            direction=unit(np.array([.29*sign,1.,.035]))
            center=np.array([sign*7.55,y-2.02,z])
            g.turn(center,direction,[(-4.,.1),(-4.,2.6),(.15,2.69),(.45,2.38),(.45,1.1)],'04')
            g.bolt(center+.61*direction,direction,1.89)
    ob=mesh('Spine | 椎节锁销',collection,*g.arrays())
    names,w=weights(np.vstack(g.positions))
    skin(ob,names,w)
    ob['stations']=len(parts)
