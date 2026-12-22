"""Extract authored rest data + evaluated FK, lens and light transforms. Run via Blender -b."""
import bpy,sys,json,math
import numpy as np
from pathlib import Path
from mathutils import Matrix
W=Path(__file__).resolve().parents[1]
cache=W.parent/'BL01_Rig/cache/v4-web'
cache.mkdir(parents=True,exist_ok=True)
pub=W/'assets/v4'
pub.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
rig=bpy.data.objects['BL01_RIG']
s.frame_set(1)
assert rig.animation_data.action.name=='BL01_Performance'
assert np.allclose(np.array(rig.matrix_world),np.eye(4))
def matrix(m):return np.array(m).T.ravel().tolist()
def pose(m):
    p,r,scale=m.decompose()
    assert np.allclose(list(scale),1,atol=1e-5)
    return [*p,r.x,r.y,r.z,r.w]
def read(data,key,n,dtype):
    x=np.empty(len(data)*n,dtype=dtype)
    data.foreach_get(key,x)
    return x.reshape(-1,n) if n!=1 else x

bones=list(rig.data.bones)
idx={b.name:i for i,b in enumerate(bones)}
spec=dict(name='白翎',source=Path(bpy.data.filepath).name,frames=s.frame_end,fps=s.render.fps,
          bones=[dict(name=b.name,parent=idx.get(b.parent.name,-1) if b.parent else -1,rest=matrix(b.matrix_local)) for b in bones],
          cuts=[dict(frame=m.frame,name=m.name.split('/')[-1].strip()) for m in sorted(s.timeline_markers,key=lambda x:x.frame) if m.camera],
          lights=[],meshes=[],textures={})
def describe_mesh(o,i):
    assert np.allclose(o.matrix_world,Matrix.Identity(4),atol=1e-6),o.name
    me=o.data
    me.calc_loop_triangles()
    p=read(me.vertices,'co',3,'f')
    normal=read(me.vertices,'normal',3,'f')
    faces=read(me.loop_triangles,'vertices',3,'i')
    mat=read(me.loop_triangles,'material_index',1,'i')
    materials=[m.name for m in me.materials]
    uv=np.zeros((len(p),2),'f')
    if me.uv_layers.active:
        ids=read(me.loops,'vertex_index',1,'i')
        corners=read(me.uv_layers.active.data,'uv',2,'f')
        uv[ids]=corners
        # UVs affect the face plate only. Keep seam duplicates in a separate corner stream.
        face_uv=corners[read(me.loop_triangles,'loops',3,'i')] if o.name.startswith('Head') else None
        if face_uv is not None:face_uv.tofile(cache/f'{i}.corners')
    groups={g.index:idx[g.name] for g in o.vertex_groups}
    joint=np.zeros((len(p),4),'u1')
    weight=np.zeros((len(p),4),'f')
    for vi,v in enumerate(me.vertices):
        for k,g in enumerate(v.groups):
            joint[vi,k]=groups[g.group]
            weight[vi,k]=g.weight
    assert np.allclose(weight.sum(1),1.,atol=.0002)
    # Blend weights sorted by magnitude for stable hemisphere selection.
    order=np.argsort(-weight,axis=1)
    joint=np.take_along_axis(joint,order,axis=1)
    weight=np.take_along_axis(weight,order,axis=1)
    values=np.zeros((len(p),3),'f')
    for j,tags in enumerate([('ResinField','Filament','Course','Sleeve'),('Saddle',),('CarbonField',)]):
        for tag in tags:
            if tag in me.attributes:
                values[:,j]=read(me.attributes[tag].data,'value',1,'f')
    for key,buffer in dict(pos=p,norm=normal,tri=faces,mat=mat,uv=uv,bones=joint,weights=weight,fields=values).items():
        buffer.tofile(cache/f'{i}.{key}')
    info=dict(name=o.name,vertices=len(p),triangles=len(faces),materials=materials,collection=o.users_collection[0].name)
    print('Mesh',i,o.name,len(p),len(faces),np.round(values.max(0),2),flush=True)
    return info

objects=sorted([o for o in s.objects if o.type=='MESH'],key=lambda o:o.name)
for i,o in enumerate(objects):spec['meshes'].append(describe_mesh(o,i))
for im in bpy.data.images:
    if im.packed_file is None:continue
    print('Packed',im.name,im.size[:],im.colorspace_settings.name,flush=True)
    role='normal' if 'Normal' in im.name else 'carbon'
    (cache/role).write_bytes(im.packed_file.data)
    spec['textures'][role]=im.name
lights=[o for o in s.objects if o.type=='LIGHT' and not o.hide_render]
for o in lights:
    spec['lights'].append(dict(name=o.name,size=[o.data.size,o.data.size_y],color=list(o.data.color),power=o.data.energy))
# The animated wrist camera has a Copy Location constraint: sample evaluated world matrices.
poses=[];cameras=[];lamps=[];witness={}
pb=[rig.pose.bones[b.name] for b in bones]
for t in range(1,s.frame_end+1):
    s.frame_set(t)
    dg=bpy.context.evaluated_depsgraph_get()
    poses.append([pose(b.parent.matrix.inverted()@b.matrix if b.parent else b.matrix) for b in pb])
    camera=s.camera.evaluated_get(dg)
    cameras.append(pose(camera.matrix_world)+[2*math.atan(.5*camera.data.sensor_height/camera.data.lens)])
    lamps.append([pose(o.evaluated_get(dg).matrix_world) for o in lights])
    if t in [1,43,82,112,134,175,209,242,288]:
        sample={}
        for i,o in enumerate(objects):
            me=o.evaluated_get(dg).data
            step=max(1,len(me.vertices)//37)
            sample[str(i)]=[[k,*me.vertices[k].co] for k in range(0,len(me.vertices),step)]
        witness[t]=sample
    if not t%24:print('Sampled',t,flush=True)
for label,buffer in [('poses',poses),('lenses',cameras),('lights',lamps)]:
    np.array(buffer,'f').tofile(cache/label)
(cache/'witness.json').write_text(json.dumps(witness),encoding='utf8')
(pub/'scene.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding='utf8')
print('Done:',len(spec['meshes']),len(bones),len(lights),flush=True)
