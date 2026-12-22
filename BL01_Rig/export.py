"""Portable rig. Only simplify shaders in the ephemeral export session."""
import bpy
from pathlib import Path
D=Path(__file__).resolve().parent
rig=bpy.data.objects['BL01_RIG']
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT')
assert not (rig.animation_data and rig.animation_data.action)
rig.select_set(True)
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    o.select_set(True)
for m in bpy.data.materials:
    if not m.node_tree:continue
    t=m.node_tree;t.nodes.clear()
    p=t.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=m.roughness
    if m.name.startswith('01F'):
        img=next(im for im in bpy.data.images if 'Hardcoat_Normal' in im.name)
        uv=t.nodes.new('ShaderNodeTexCoord')
        mapping=t.nodes.new('ShaderNodeMapping')
        mapping.inputs['Scale'].default_value=(3.8,3.8,1)
        tex=t.nodes.new('ShaderNodeTexImage');tex.image=img
        normal=t.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.06
        t.links.new(uv.outputs['UV'],mapping.inputs['Vector'])
        t.links.new(mapping.outputs[0],tex.inputs[0]);t.links.new(tex.outputs[0],normal.inputs['Color'])
        t.links.new(normal.outputs[0],p.inputs['Normal'])
    optical={'08':.18,'07':.64,'21':.62,'12':.91,'14':.44,'15':.72,'16':.915,'18':.89}
    if m.name[:2] in optical:
        p.inputs['Alpha'].default_value=optical[m.name[:2]]
        p.inputs['Roughness'].default_value=.13 if m.name.startswith('08') else .235
    if m.name.startswith('10'):
        p.inputs['Emission Color'].default_value=m.diffuse_color
        p.inputs['Emission Strength'].default_value=1.8
    t.links.new(p.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
status=bpy.ops.export_scene.fbx(filepath=str(D/'BL01_白翎.fbx'),use_selection=True,
    object_types={'MESH','ARMATURE'},use_mesh_modifiers=False,add_leaf_bones=False,
    bake_anim=False,path_mode='COPY',embed_textures=True,axis_forward='-Z',axis_up='Y',colors_type='NONE',
    use_armature_deform_only=False)
assert 'FINISHED' in status
print('FBX saved',flush=True)
