"""Evaluate actual poses, weights and the mating surfaces after loading the saved .blend."""
import sys,bpy,json,numpy as np
from mathutils import Vector,Matrix
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from finger_check import inspect
sc=bpy.context.scene
rig=bpy.data.objects['BL01_RIG']
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
meshes=[o for o in sc.objects if o.type=='MESH']
liner=bpy.data.objects.get('Frame | 透光内衬')
assert liner is not None and liner.parent==rig and len(liner.data.polygons)>0
assert len(meshes)==86 and len(rig.data.bones)==48
wall=next(m for m in bpy.data.objects['Body | BL-01'].data.materials if m.name.startswith('14 /'))
trans=next(n for n in wall.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Transmission Weight']
assert trans.is_linked and trans.links[0].from_node.inputs[3].default_value>.4
assert any(n.type=='BSDF_TRANSPARENT' for n in wall.node_tree.nodes)
mats={m for o in meshes for m in o.data.materials}
assert len(mats)==19 and all(m.node_tree for m in mats)
images={n.image for m in mats for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image}
assert images and all(i.packed_file for i in images)
report={'materials':sorted(m.name for m in mats),'bones':len(rig.data.bones),'meshes':len(meshes),'frames':{},'ik_mm':{}}
report['finger_rotation_mm']=inspect(rig)
err=influences=vertices=0
for ob in meshes:
    assert ob.parent==rig and ob.modifiers[0].use_deform_preserve_volume
    assert all(rig.data.bones[g.name].use_deform for g in ob.vertex_groups)
    v=ob.data.vertices
    vertices+=len(v)
    influences=max(influences,max(len(p.groups) for p in v))
    err=max(err,max(abs(sum(g.weight for g in p.groups)-1) for p in v))
report.update(max_weight_error=err,vertices=vertices,max_influences=influences)
print('weights',err,influences,flush=True)
assert err<1e-5 and influences<=4
parts=[bpy.data.objects[n] for n in ['Body | BL-01','Head | HD']]
for ob in parts:
    light=ob.data.attributes.get('ResinField')
    dark=ob.data.attributes.get('CarbonField')
    assert light and dark, 'missing continuous finish masks'
    fields=[]
    for attr in (light,dark):
        vec=np.empty(len(ob.data.vertices),'f')
        attr.data.foreach_get('value',vec)
        assert np.all((vec>=0)&(vec<=1))
        fields.append(vec)
    assert np.allclose(fields[0]+fields[1],1,atol=1.e-5)
    assert ((fields[0]>.1)&(fields[0]<.9)).mean()>.001
    assert all(any(n.type=='ATTRIBUTE' and n.attribute_name in ('ResinField','CarbonField') for n in m.node_tree.nodes) for m in ob.data.materials)
def coords(ob):
    me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    buf=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',buf)
    assert np.isfinite(buf).all()
    return buf.reshape(-1,3)*1000
def edges(ob,v):
    buf=np.empty(2*len(ob.data.edges),'i');ob.data.edges.foreach_get('vertices',buf)
    a,b=buf.reshape(-1,2)[::11].T
    lengths=np.linalg.norm(v[a]-v[b],axis=1)
    ok=lengths>.3
    return a[ok],b[ok],lengths[ok]
rig.animation_data_create()
act=bpy.data.actions['BL01_Range']
rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
sc.frame_set(1)
rest=[coords(o) for o in parts]
measure=[edges(o,v) for o,v in zip(parts,rest)]
head=rest[1];body=rest[0]
hand_mesh={side:bpy.data.objects['Hand.'+side+' | 掌弓与指链'] for side in ('L','R')}
hand_rest={side:coords(o) for side,o in hand_mesh.items()}
refer=np.empty(len(liner.data.vertices),'i')
liner.data.attributes['WallIndex'].data.foreach_get('value',refer)
inset=np.linalg.norm(coords(liner)-body[refer],axis=1)
report['liner_vertices']=len(inset)
report['nearest_rest_vertex_mm_p10_p50_p90']=np.percentile(inset,[10,50,90]).tolist()
assert np.isfinite(inset).all() and np.percentile(inset,1)>.45 and 1.<np.median(inset)<4.
report['spine_stations']=int(bpy.data.objects['Spine | 椎节锁销']['stations'])
assert report['spine_stations']>=16
crown=float(head[:,2].max())
chin=float(head[(abs(head[:,0])<18)&(head[:,1]<-65),2].min())
base=float(body[abs(body[:,0])<40,2].min())
report['projected_ratio']=(crown-base)/(crown-chin)
assert abs(report['projected_ratio']-834/222)<.0001
cuff=bpy.data.objects['蓝管 | 透光束箍']
assert cuff.data.attributes.get('Sleeve') is not None
assert any(n.type=='ATTRIBUTE' and n.attribute_name=='Sleeve' and n.outputs['Fac'].is_linked for n in cuff.data.materials[0].node_tree.nodes)
assert sum(o.name.endswith('靛蓝护槽') for o in meshes)==22
hair=bpy.data.objects['胸腹 | 透光单丝']
assert len(hair.data.vertices)==hair['strand_count']*60*5 and hair['strand_count']>=3000
assert len(bpy.data.objects['蓝管 | 透光束箍'].data.vertices)==54*6*28
normal=next(im for im in images if 'Hardcoat' in im.name)
assert tuple(normal.size)==(2048,2048) and normal.colorspace_settings.name=='Non-Color'
face=next(m for m in mats if m.name.startswith('01F'))
assert any(n.type=='NORMAL_MAP' and n.outputs[0].is_linked for n in face.node_tree.nodes)
tubes=[o for o in meshes if o.name.endswith('管壁')]
assert len(tubes)==22
assert bpy.data.objects['腕肘 | 光学箍与嵌件']['cuffs']==6
for tube in tubes:
    core=bpy.data.objects[tube.name.replace('管壁','蓝芯')]
    assert .65<core['radius_mm']/tube['radius_mm']<.9
    assert tube['radius_mm']>=4.
report.update(ducts=len(tubes),strands=hair['strand_count'],bundles=hair['bundle_count'],normal=normal.name,
              outer_diameters_mm=sorted({round(o['radius_mm']*2,2) for o in tubes}))
def hair_length():
    lines=coords(hair).reshape(-1,60,5,3).mean(2)
    return np.linalg.norm(np.diff(lines,axis=1),axis=2).sum(1)
neutral_hair=hair_length()
assert np.all(neutral_hair>0.)
assert all(n in bpy.data.objects for n in ['颞侧 | BL-01 墨色','肩部 | BL-01 反白'])
# All single-face boundary edges, plus a neighbourhood inside the two cuts.
def boundary(mesh):
    loops=np.empty(len(mesh.loops),'i')
    mesh.loops.foreach_get('edge_index',loops)
    outside=np.bincount(loops,minlength=len(mesh.edges))==1
    idx=np.empty(len(mesh.edges)*2,'i')
    mesh.edges.foreach_get('vertices',idx)
    return np.unique(idx.reshape(-1,2)[outside])
bounds=[boundary(o.data) for o in parts]
report['boundary_counts']=[len(ids) for ids in bounds]
wrist=bounds[0][body[bounds[0],2]<500]
assert len(wrist)>100 and np.max(abs(body[wrist,2]-205.4))<.001
assert min(np.sum(body[wrist,0]*sign>180) for sign in (1,-1))>50
assert (abs(body[wrist,0])>180).all()
report['wrist_cut_vertices']=len(wrist)
rim=[np.union1d(np.setdiff1d(bounds[0],wrist),np.flatnonzero(rest[0][:,2]>828.9)),
     np.union1d(bounds[1],np.flatnonzero(rest[1][:,2]<825.1))]
# Read the actual outer bearing radii at each axial position from its mesh.
seat=coords(bpy.data.objects['N01 | 承力过渡座'])
heights=np.unique(seat[:,2])
outer=np.stack([np.ptp(seat[seat[:,2]==z,:2],axis=0)/2 for z in heights])
points=np.vstack([a[k] for a,k in zip(rest,rim)])
xy=points[:,:2]-[0,12]
assert points[:,2].min()>heights.min() and points[:,2].max()<heights.max()
radii=np.column_stack([np.interp(points[:,2],heights,col) for col in outer.T])
fraction=np.linalg.norm(xy/radii,axis=1)
report['socket_max_fraction']=float(fraction.max())
report['min_radial_allowance_mm']=float(((1.-fraction)*radii.min(1)).min())
report['socket_sample_count']=sum(map(len,rim))
assert all(len(ids)>200 for ids in rim)
print('socket',report['socket_max_fraction'],report['socket_sample_count'],flush=True)
def elbow_edges(ob,v,side):
    keep=(v[:,0]*side>159)&(np.abs(v[:,2]-443)<49)
    buf=np.empty(2*len(ob.data.edges),'i')
    ob.data.edges.foreach_get('vertices',buf)
    es=buf.reshape(-1,2)
    a,b=es[keep[es].all(1)].T
    lengths=np.linalg.norm(v[a]-v[b],axis=1)
    ok=lengths>.3
    return a[ok],b[ok],lengths[ok]
elbows={k:elbow_edges(parts[0],rest[0],sg) for k,sg in [('L',1),('R',-1)]}
for frame in [1,13,25,37,49,61,73,85,96]:
    sc.frame_set(frame)
    ref=rig.pose.bones['neck'].matrix@rig.data.bones['neck'].matrix_local.inverted()
    relative=np.array(ref.inverted())
    stats={}
    for index,ob in enumerate(parts):
        v=coords(ob);orig=rest[index]
        k=rim[index]
        site=v[k]@relative[:3,:3].T+relative[:3,3]*1000
        drift=np.linalg.norm(site-orig[k],axis=1)
        a,b,l=measure[index]
        stretch=np.linalg.norm(v[a]-v[b],axis=1)/l
        delta=np.linalg.norm(v-orig,axis=1)
        stats[ob.name]=dict(max_displacement_mm=float(delta.max()),max_rim_drift_mm=float(drift.max()),
            edge_ratio_p01_p50_p99=np.percentile(stretch,[1,50,99]).tolist())
        assert drift.max()<.002
        if frame in (25,49,73):assert delta.max()>(100 if index==0 else 15)
        if frame in (1,96):assert delta.max()<.002
        if not index:
            for side,sign in [('L',1),('R',-1)]:
                u,w,base=elbows[side]
                lengths=np.linalg.norm(v[u]-v[w],axis=1)/base
                bad=int(((lengths>1.5)|(lengths<.5)).sum())
                stats[side+'_elbow']={'outside':bad,'count':len(u),'range':np.percentile(lengths,[1,99]).tolist()}
                assert bad<len(u)*.001
                d=np.linalg.norm(coords(hand_mesh[side])-hand_rest[side],axis=1)
                stats[side+'_hand_mm']=float(d.mean())
                if frame in (1,96):assert d.max()<.002
                if frame==73:assert d.mean()>70.
            dist=np.linalg.norm(coords(liner)-v[refer],axis=1)
            stats['liner_max_depth_change_mm']=float(abs(dist-inset).max())
            # Close surface witnesses track the adjacent wall. A hollow backing also has inner
            # faces for which the reference vertex can be on a separate shell across the cavity.
            witnesses=abs(dist-inset)[inset<3.]
            stats['near_liner_p99_mm']=float(np.percentile(witnesses,99))
            assert stats['near_liner_p99_mm']<2.5
    stats['filament_length_ratio_p01_p99']=np.percentile(hair_length()/neutral_hair,[1,99]).tolist()
    assert np.isfinite(stats['filament_length_ratio_p01_p99']).all()
    report['frames'][frame]=stats
    print(frame,stats['Body | BL-01']['edge_ratio_p01_p50_p99'],stats['Head | HD']['max_rim_drift_mm'],flush=True)
rig.animation_data.action=None
for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
for side in ('L','R'):
    target=rig.pose.bones['wrist_IK.'+side]
    fore=rig.pose.bones['forearm.'+side]
    target.matrix=Matrix.Translation(Vector((0,-.17,.116)))@target.matrix.copy()
    fore.constraints[0].influence=1.
    bpy.context.view_layer.update()
    report['ik_mm'][side]=(target.head-fore.tail).length*1000
print('Wrist IK',report['ik_mm'],flush=True)
(D/'checks'/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
assert max(report['ik_mm'].values())<1.0 and report['socket_max_fraction']<1.
print('PASS')
