"""BL-01 V4 output checks, working from the saved scene and evaluated mesh."""
import bpy,numpy as np,json
from pathlib import Path
D=Path(__file__).resolve().parent
sc=bpy.context.scene
rig=bpy.data.objects['BL01_RIG']
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
for hand in [o for o in sc.objects if o.name.startswith('Hand.')]:
    assert hand.data.attributes.get('Hinge') is not None,'no transverse hinge parts'
    for n in ['index','thumb','middle','ring','little']:
        assert sum(g.name.startswith(n+'.') for g in hand.vertex_groups)==3
for side in 'LR':
    obj=bpy.data.objects.get('Cap.'+side+' | 整体碳纤肩壳')
    assert obj and len(obj.data.materials)==1 and obj.data.materials[0].name.startswith('03')
rack=bpy.data.objects.get('Ferrules | 肌束接座')
assert rack is not None,'missing crimp sockets'
for side in 'LR':
    hand=next(o for o in sc.objects if o.name.startswith('Hand.'+side))
    h=np.empty(len(hand.data.vertices),'i')
    hand.data.attributes['Hinge'].data.foreach_get('value',h)
    assert len(np.unique(h))==16 and min(np.bincount(h)[1:])>2000
    for i,name in enumerate(('index','middle','ring','little','thumb')):
        for j in range(3):
            real={hand.vertex_groups[v.groups[0].group].name for v in hand.data.vertices if h[v.index]==3*i+j+1}
            pb=rig.pose.bones[f'{name}.{j+1:02}.{side}']
            assert real=={pb.name,pb.parent.name}

def coords(ob):
    evaluated=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v=np.empty(len(evaluated.data.vertices)*3,'f')
    evaluated.data.vertices.foreach_get('co',v)
    return v.reshape(-1,3).astype('d')*1000.

# The release only needs socket assignments and scalar baseline measurements.
reference=D/'checks'/'socket_reference.npz'
full=(D/'cache/sockets.npz').exists() and (D/'cache/body_v3.npz').exists()
plan=np.load(D/'cache/sockets.npz' if full else reference)
owners=np.empty(len(rack.data.vertices),'i')
rack.data.attributes['SocketId'].data.foreach_get('value',owners)
ports=np.unique(owners)
assert np.array_equal(ports,np.arange(120))
hair=bpy.data.objects['胸腹 | 透光单丝']
body=bpy.data.objects['Body | BL-01']
act=bpy.data.actions['BL01_Range']
rig.animation_data_create()
rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
groups=plan['groups'].ravel()
report=dict(ends=len(groups),sockets=len(ports),frames={})
def find_section(rest,base,direction,z,radius):
    # Locate rings by design station and bore radius, independently of loft order and sampling.
    offset=rest-base[owners]
    heights=np.sum(offset*direction[owners],axis=1)
    r=np.linalg.norm(offset-heights[:,None]*direction[owners],axis=1)
    picks=np.flatnonzero((abs(heights-z)<.001)&(abs(r-radius[owners])<.001))
    counts=np.bincount(owners[picks],minlength=len(ports))
    assert counts.min()>=12 and counts.min()==counts.max()
    return picks[np.argsort(owners[picks],kind='stable')].reshape(len(ports),-1)

for frame in (1,13,25,37,49,61,73,85,96):
    sc.frame_set(frame)
    xyz=coords(rack)
    outer=coords(body)
    points=outer[plan['anchors']]
    if frame==1:
        specs=plan['ports']
        normals=np.zeros_like(points)
        normals[:,1]=specs[:,8]
        stud=find_section(xyz,points,normals,-.25,.7*specs[:,6])
        bore_low,bore_high=[find_section(xyz,specs[:,:3],specs[:,3:6],z,specs[:,6]+.12) for z in (-1.1,.28)]
    post=xyz[stud].mean(1)
    seat_error=np.max(abs(np.linalg.norm(post-points,axis=1)-.25))
    lo=xyz[bore_low]
    hi=xyz[bore_high]
    hub=lo.mean(1)
    vec=hi.mean(1)-hub
    length=np.linalg.norm(vec,axis=1)
    axis=vec/length[:,None]
    radii=np.linalg.norm(lo-hub[:,None],axis=2).min(1)*np.cos(np.pi/lo.shape[1])
    tips=coords(hair).reshape(-1,60,5,3)[:,[0,-1]].reshape(-1,5,3)
    delta=tips-hub[groups,None]
    axial=np.sum(delta*axis[groups,None],axis=2)
    radial=np.linalg.norm(delta-axial[:,:,None]*axis[groups,None],axis=2)
    slack=np.minimum(radii[groups,None]-radial,np.minimum(axial,length[groups,None]-axial))
    row=dict(min_clearance_mm=float(slack.min()),max_seat_error_mm=float(seat_error),
             loose_ends=int((slack.min(1)<=0).sum()))
    print(frame,row,flush=True)
    assert row['loose_ends']==0 and seat_error<.005
    report['frames'][frame]=row
    if frame==1:
        def depth(v,region):
            x,y,z=v.T
            mask=(abs(z-605)<8)&region(abs(x))
            return float(-y[mask].min())
        def profile(v):
            centre=depth(v,lambda x:x<10)
            sides=depth(v,lambda x:abs(x-55)<12)
            return dict(centre=centre,side=sides,camber=sides-centre)
        if full:
            raw=np.load(D/'cache'/'body_v3.npz')['v']
            report['before_mm']=profile(raw)
            assert np.max(abs(raw[raw[:,2]<426]-outer[raw[:,2]<426]))<.001
        else:
            report['before_mm']=json.loads(plan['before_mm'].item())
            print('Using reference measurements. Raw pre-fit vertex comparison requires full rebuild.')
        report['after_mm']=profile(outer)
        print(report['before_mm'], report['after_mm'])
        assert report['after_mm']['camber']>report['before_mm']['camber']+15.
        if full:
            np.savez_compressed(reference,anchors=plan['anchors'],ports=plan['ports'],
                                groups=plan['groups'],before_mm=json.dumps(report['before_mm']))
(D/'checks'/'assembly.json').write_text(json.dumps(report,indent=2),encoding='utf8')
