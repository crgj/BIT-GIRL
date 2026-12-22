"""Import the exchange copy into a clean Blender session and exercise its skin."""
import sys,bpy,numpy as np,json
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from finger_check import inspect
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.fbx_import(filepath=str(D/'BL01_白翎.fbx'))
objs=bpy.context.scene.objects
rig=next(o for o in objs if o.type=='ARMATURE')
meshes=[o for o in objs if o.type=='MESH']
report={'bones':len(rig.data.bones),'meshes':len(meshes),'materials':{m.name:[round(c,3) for c in m.diffuse_color] for m in bpy.data.materials},'weighted':sum(bool(len(o.vertex_groups)) and any(mod.type=='ARMATURE' and mod.object==rig for mod in o.modifiers) for o in meshes)}
report['embedded_images']=[im.name for im in bpy.data.images if im.packed_file]
alpha={m.name[:2]:next((n.inputs['Alpha'].default_value for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) for m in bpy.data.materials if m.node_tree}
report['imported_alpha']=alpha
print(report,flush=True)
print('Optical alphas',alpha,flush=True)
assert any('Hardcoat' in name for name in report['embedded_images'])
assert report['bones']==48 and report['meshes']==report['weighted']==86 and len(report['materials'])>=19
assert abs(alpha['14']-.44)<.01 and abs(alpha['15']-.72)<.01
report['finger_rotation_mm']=inspect(rig)
for token,bone in [('Head','head'),('Body','upper_arm.L'),('Body','upper_arm.R')]:
    ob=next(o for o in meshes if o.name.startswith(token))
    def points():
        dg=bpy.context.evaluated_depsgraph_get()
        me=ob.evaluated_get(dg).data
        v=np.empty(3*len(me.vertices),'f')
        me.vertices.foreach_get('co',v)
        return v.reshape(-1,3)
    rest=points()
    pb=rig.pose.bones[bone];pb.rotation_mode='XYZ'
    pb.rotation_euler.z=.35
    diff=np.linalg.norm(points()-rest,axis=1)
    report[bone]=int((diff>1.e-4).sum())
    assert report[bone]>5000
    pb.rotation_euler.z=0
(D/'checks'/'roundtrip.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('Verified rig',report['head'],report['upper_arm.L'],report['upper_arm.R'])
