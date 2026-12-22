"""B4-01 elbow fit study, mm, CadQuery 2.7. Run in the project folder. No structural load certification."""
import cadquery as cq
from pathlib import Path
from math import pi, radians, sin, cos
import json, csv, itertools, os
P=Path(__file__).resolve().parent
os.chdir(P)
W=cq.Workplane
def circle(r,z,t,x=0,y=0):
    return W('XY',origin=(x,y,z)).circle(r).extrude(t)
def ring(ro,ri,z,h):
    return W('XY',origin=(0,0,z)).circle(ro).circle(ri).extrude(h)
def slot(x,y,length,diam,z,h):
    return W('XY',origin=(x,y,z)).slot2D(length,diam).extrude(h)
def turn(s,a):
    return s.rotate((0,0,0),(0,0,1),a)
def add(name,shape,color,dz=0):
    assert shape.val().isValid(),name
    parts[name]=shape
    data[name]=(color,dz)
def loc(s,x,y,z=0):
    return s.translate((x,y,z))
def cut_z(s,x,y,d):
    return s.cut(circle(d/2,-50,100,x,y))
parts={};data={}
# Each cheek has one Ø26 bearing bore, two tie holes and a long weight-relief slot.
for k,sign in [('N',-1),('P',1)]:
    z=sign*18-4
    cheek=slot(-53,0,144,38,z,8).cut(slot(-44,0,43,15,z-1,10))
    for x,d in [(0,26),(-81,5.4),(-107,5.4)]:
        cheek=cut_z(cheek,x,0,d)
    add('cheek_'+k,cheek.faces('>Z or <Z').edges().chamfer(0.25),'#C9D4DD',sign*54)
    add('bearing_6000_'+k,ring(13,5,z,8),'#566976',sign*32)
    add('spacer_'+k,ring(7,5,sign*12-2,4),'#9CABB8',sign*17)
for x in [-81,-107]:
    add('tie_sleeve_'+str(-x),loc(ring(6.5,2.7,-14,28),x,0),'#6F8494')
    add('bolt_proxy_'+str(-x),circle(2.5,-22,44,x).union(circle(4.25,22,4,x)),'#46606B',72)
    add('nut_proxy_'+str(-x),W('XY',origin=(x,0,-26)).polygon(6,9.2).circle(2.5).extrude(4),'#364F61',-69)
# Monolithic forearm lever and pulley. Bearings carry the rotating 10 mm axle.
shaft=circle(5,-24,48)
wheel=circle(21,-10,20)
for sg in [-1,1]:
    wheel=wheel.cut(ring(24,17.5,sg*7-1.35,2.7))
    # Radial cable termination pilot at +/-45 degrees. Clamp omitted.
    drill=W('YZ',origin=(11,0,sg*7)).circle(1.1).extrude(12)
    wheel=wheel.cut(turn(drill,-sg*45))
lever=slot(65,0,146,16,-3,6).cut(slot(68,0,81,8,-4,8))
for x in [117,130]:
    lever=cut_z(lever,x,0,5.4)
rotor=cut_z(wheel.union(lever),0,0,10)
# 3 mm transverse pin links axle to hub at midplane.
drill=W('XZ',origin=(0,28,0)).circle(1.5).extrude(56)
shaft=shaft.cut(drill)
rotor=rotor.cut(drill)
pin=W('XZ',origin=(0,20,0)).circle(1.5).extrude(40)
pos=45
add('axle',turn(shaft,pos),'#607783',-91)
add('cross_pin',turn(pin,pos),'#E4644B')
add('grooved_output_arm',turn(rotor,pos),'#324957')
R=18.5
def tendon(angle,sign):
    a0=sign*90;end=angle-sign*45
    def v(a):return cq.Vector(R*cos(radians(a)),R*sin(radians(a)),sign*7)
    start=cq.Vector(-125,sign*R,sign*7)
    route=cq.Wire.assembleEdges([cq.Edge.makeLine(start,v(a0)),cq.Edge.makeThreePointArc(v(a0),v((a0+end)*.5),v(end))])
    return W('YZ',origin=start.toTuple()).circle(1).sweep(route,isFrenet=True)
for i,s in [('flex',1),('extend',-1)]:
    add(i+'_tendon',tendon(pos,s),('#EE5B45' if s==1 else '#0BABAA'),s*5)
def overlaps(a,b):
    aa,bb=a.val().BoundingBox(),b.val().BoundingBox()
    if any(getattr(aa,k+'max')<=getattr(bb,k+'min')+1e-6 or getattr(bb,k+'max')<=getattr(aa,k+'min')+1e-6 for k in 'xyz'):return 0.
    return sum(t.Volume() for t in a.val().intersect(b.val()).Solids())
def check():
    static=[k for k in parts if k not in ['axle','cross_pin','grooved_output_arm','flex_tendon','extend_tendon']]
    pairs=0;worst=0;rows=[]
    for a in range(0,91,5):
        test=parts.copy()
        for k in ('axle','cross_pin','grooved_output_arm'): test[k]=turn(parts[k],a-pos)
        for i,s in [('flex',1),('extend',-1)]:test[i+'_tendon']=tendon(a,s)
        for k,l in itertools.combinations(test,2):
            if a and k in static and l in static:continue
            vol=overlaps(test[k],test[l]);pairs+=1;worst=max(vol,worst)
            assert vol<1e-5,(a,k,l,vol)
        ds=R*radians(a)
        rows.append([a,round(ds,4),round(-ds,4),135-a,135+a])
    with open('stroke.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['angle_deg','flex_takeup_mm','extend_takeup_mm','flex_wrap_deg','extend_wrap_deg']);w.writerows(rows)
    return dict(poses=len(rows),step_deg=5,checks=pairs,max_overlap_mm3=worst,stroke_mm=R*pi/2)
def assembly(spread=False):
    a=cq.Assembly(name='B4elbow')
    for k,p in parts.items():
        c,d=data[k]
        rgb=[int(c[i:i+2],16)/255 for i in (1,3,5)]
        a.add(loc(p,0,0,d if spread else 0),name=k,color=cq.Color(*rgb))
    return a
if __name__=='__main__':
    assembly().save('B4_elbow.step')
    assembly(True).save('B4_exploded.step')
    back=cq.importers.importStep('B4_elbow.step').solids().vals()
    assert len(parts)==len(back) and all(s.isValid() for s in back)
    print('STEP solids reimported',len(back),flush=True)
    result=check()
    result['step_solids']=len(back)
    print(result)
    Path('verification.json').write_text(json.dumps(result,indent=2),encoding='utf8')
