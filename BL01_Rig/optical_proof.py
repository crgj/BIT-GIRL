"""Cycles crop experiment. The crop uses the same Profile camera, lights and colour transform as render.py."""
import sys, bpy
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from optics import optix
from surfaces import core_stops
s=bpy.context.scene
optix(s)
s.camera=bpy.data.objects['Profile']
s.cycles.samples=40
s.cycles.max_bounces=8
r=s.render
r.use_persistent_data=True
r.resolution_x=1104
r.resolution_y=2112
r.resolution_percentage=100
r.use_border=r.use_crop_to_border=True
r.border_min_x=425/1104
r.border_max_x=625/1104
r.border_min_y=1-690/2112
r.border_max_y=1-370/2112
obj=bpy.data.objects['蓝管 | 透光束箍']
m=obj.data.materials[0]
# Evaluate the optical change on the clamp object alone. No saved scene mutations.
mat=m.copy()
obj.data.materials[0]=mat
mix=next(n for n in mat.node_tree.nodes if n.label=='薄壁透光')
fac=mix.inputs[0].links[0].from_node
remap=fac.inputs[2].links[0].from_node if fac.type=='MIX_RGB' else fac
core=next(m for m in bpy.data.materials if m.name.startswith('10 /'))
ramp=next(n for n in core.node_tree.nodes if n.label=='靛蓝至冰蓝').color_ramp
# The last three take the same liquid spectrum with different sleeve transmittances.
for index,(direct,fog,edge) in enumerate([(.19,0.,.02),(.53,.009,.02),(.66,.019,.02),(.74,.030,.02),(.72,.027,.39),(.83,.027,.56),(.92,.027,.72)]):
    remap.inputs[3].default_value=direct
    remap.inputs[4].default_value=edge
    stops=core_stops(fog) if index>=4 else core_stops(fog,.41,1.)
    for el,(_,color) in zip(ramp.elements,stops):
        el.color=(*color,1.)
    r.filepath=str(D/'checks'/('optic_%d.png'%index))
    print('CROP',index,direct,fog,flush=True)
    bpy.ops.render.render(write_still=True)
