"""Fixed camera, identical physical lighting. Half rate preview of the rig action."""
from pathlib import Path
import bpy,math
D=Path(__file__).resolve().parent
output=D/'cache/motion'
output.mkdir(exist_ok=True)
sc=bpy.context.scene
rig=bpy.data.objects['BL01_RIG']
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
rig.animation_data_create()
a=bpy.data.actions['BL01_Range']
rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
sc.camera=bpy.data.objects['Action']
sc.camera.location=(0,-3,.552);sc.camera.rotation_euler=(math.pi/2,0,0)
sc.camera.data.ortho_scale=1.32
import sys
sys.path.insert(0,str(D))
from optics import optix
optix(sc)
sc.cycles.samples=10
sc.cycles.denoiser='OPTIX'
sc.cycles.use_denoising=True
sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=8
sc.render.use_persistent_data=True
sc.render.resolution_x=800;sc.render.resolution_y=800;sc.render.resolution_percentage=100
for i in [12,24,36]+[k for k in range(48) if k not in (12,24,36)]:
    sc.frame_set(i*2+1)
    sc.render.filepath=str(output/f'{i:03d}.png')
    bpy.ops.render.render(write_still=True)
