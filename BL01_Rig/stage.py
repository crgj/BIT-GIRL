"""FK range test is stored separately so opening the rig never forces playback."""
def pose(fr,rotations):
    sc.frame_set(fr)
    rotations=dict(rotations)
    for side,sg in [('L',1.),('R',-1.)]:
        scale={25:(.7 if side=='L' else 0.),49:(.62 if side=='R' else 0.),73:1.}.get(fr,0.)
        for finger,amplitude in [('index',.65),('middle',.86),('ring',1.),('little',1.06),('thumb',.45)]:
            for j,angle in enumerate([14.,24.,12.],1):
                k=angle*amplitude*scale
                rotations[f'{finger}.{j:02}.{side}']=(k*.6 if finger=='thumb' else 0,sg*k,0)
    for pb in rig.pose.bones:
        q=Quaternion((1,0,0,0))
        if pb.name in rotations:
            from mathutils import Euler
            q=Euler([math.radians(x) for x in rotations[pb.name]],'XYZ').to_quaternion()
            basis=pb.bone.matrix_local.to_quaternion()
            q=basis.inverted()@q@basis
            if pb.name.split('.')[0] in ('thumb','index','middle','ring','little'):
                q=Quaternion((0,0,1),math.radians(abs(rotations[pb.name][1])))
        pb.rotation_quaternion=q
        if pb.bone.use_deform:
            pb.keyframe_insert(data_path='rotation_quaternion',frame=fr,group=pb.name)
poses={1:{},25:{'lumbar':(0,0,6),'thorax':(1,2,8),'neck':(0,0,9),'head':(-4,2,20),
'clavicle.L':(0,-6,0),'upper_arm.L':(-13,-25,-6),'forearm.L':(-60,0,1),'hand.L':(12,0,5),
'upper_arm.R':(-8,9,0),'forearm.R':(-19,0,0)},
49:{'lumbar':(2,0,-8),'thorax':(1,-4,-9),'neck':(0,0,-10),'head':(6,-2,-21),
'clavicle.R':(0,6,-4),'upper_arm.R':(-24,29,-6),'forearm.R':(-66,0,0),'hand.R':(4,4,-9),
'upper_arm.L':(-6,-12,0),'forearm.L':(-27,0,0)},
73:{'thorax':(4,0,0),'neck':(2,0,0),'head':(6,0,0),'upper_arm.R':(-27,9,0),'upper_arm.L':(-27,-9,0),'forearm.L':(-59,0,-8),'forearm.R':(-59,0,8)},96:{}}
sc.frame_start=1;sc.frame_end=96;sc.render.fps=24
for fr,rot in poses.items():pose(fr,rot)
act=rig.animation_data.action
act.name='BL01_Range';act.use_fake_user=True
rig.animation_data.action=None
for pb in rig.pose.bones:pb.matrix_basis=Matrix.Identity(4)
sc.frame_set(1)
for frame,label in [(1,'Neutral'),(25,'Lift L'),(49,'Lift R'),(73,'Flex'),(96,'Rest')]:
    sc.timeline_markers.new(label,frame=frame)
rig['Action']='BL01_Range'
bpy.context.view_layer.update()
def point(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(name,location,target,h):
    o=bpy.data.objects.new(name,bpy.data.cameras.new(name));studio.objects.link(o)
    o.location=location;o.data.type='ORTHO';o.data.ortho_scale=h;point(o,target);return o
sc.camera=camera('Front',(0,-3,.553),(0,0,.553),1.209)
camera('Profile',(-3,0,.553),(0,0,.553),1.209)
camera('Back',(0,3,.553),(0,0,.553),1.209)
camera('Portrait',(-.51,-2.5,.916),(0,0,.916),.45)
camera('Action',(.24,-3.,.588),(0,0,.588),1.33)
def area(name,location,energy,w,h,c):
    la=bpy.data.lights.new(name,'AREA')
    la.energy=energy;la.shape='RECTANGLE';la.size=w;la.size_y=h;la.color=c
    o=bpy.data.objects.new(name,la);studio.objects.link(o);o.location=location;point(o,(0,0,.60))
area('Key',(-.94,-1.15,1.9),61,1.1,1.65,(1,.94,.90))
area('Fill',(.89,-.86,1.08),36,.76,1.4,(.78,.87,1))
area('Edge',(.51,.8,1.45),87,.51,1.15,(.78,.88,1))
area('Strip',(-.74,.35,.75),36,.14,1.18,(.92,.97,1))
world=bpy.data.worlds.new('Gallery');sc.world=world;world.use_nodes=True
tree=world.node_tree
bg=tree.nodes['Background'];bg.inputs['Strength'].default_value=1
path=tree.nodes.new('ShaderNodeLightPath')
mix=tree.nodes.new('ShaderNodeMixRGB')
mix.inputs[1].default_value=(.28,.3,.36,1);mix.inputs[2].default_value=(.79,.813,.862,1)
tree.links.new(path.outputs['Is Camera Ray'],mix.inputs[0]);tree.links.new(mix.outputs[0],bg.inputs[0])
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True
sc.cycles.max_bounces=5;sc.cycles.transmission_bounces=4;sc.cycles.sample_clamp_indirect=4
sc.render.resolution_x=1120;sc.render.resolution_y=1760;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.filepath='//renders/BL01.png'
from surfaces import light
light(sc)
studio.hide_select=True
for ob in studio.objects:ob.hide_set(True)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
        v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
        v.overlay.show_floor=False;v.overlay.show_axis_x=False;v.overlay.show_axis_y=False;v.overlay.show_extras=False
        v.region_3d.view_distance=1.78;v.region_3d.view_location=Vector((0,0,.565))
        v.region_3d.view_rotation=Quaternion((1,0,0),math.pi/2);v.region_3d.view_perspective='ORTHO'
        v.clip_start=.0008
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='POSE')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'BL01_白翎.blend'),compress=True,relative_remap=False)
print('Saved',len(deformed),'weighted meshes',len(skeleton.bones),'bones',flush=True)
