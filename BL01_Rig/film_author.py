"""BL-01 | V4. Create an independent performance with five cameras, in metres."""
import bpy, sys, math
from mathutils import Quaternion, Vector, Euler
from pathlib import Path
D=Path(__file__).resolve().parent
sc=bpy.context.scene
rig=bpy.data.objects['BL01_RIG']
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
rig.animation_data_clear()
original=bpy.data.actions['BL01_Range']
original.use_fake_user=True
sc.timeline_markers.clear()
sc.frame_start=1;sc.frame_end=288;sc.render.fps=24;sc.render.fps_base=1.
sc.render.resolution_x=1080;sc.render.resolution_y=1350;sc.render.resolution_percentage=100
rad=math.radians
def animate(n,t,rot):
    pb=rig.pose.bones[n]
    pb.rotation_mode='QUATERNION'
    pb.rotation_quaternion=rot
    pb.keyframe_insert(data_path='rotation_quaternion',frame=t,group=n)
def sequence(bone,*keys):
    basis=rig.pose.bones[bone].bone.matrix_local.to_quaternion()
    for t,x,y,z in keys:
        rot=Euler(tuple(map(rad,(x,y,z))),'XYZ').to_quaternion()
        animate(bone,t,basis.inverted()@rot@basis)
# A slow awakening. Gaze leads the chest and the shoulder leads the elbow.
sequence('lumbar',(1,0,0,5),(41,0,0,3),(101,1,0,-6),(141,1,0,-7),(202,0,-1,6),(240,-1,0,4),(282,0,0,0))
sequence('thorax',(1,1,0,7),(39,-2,0,4),(94,2,-2,-8),(134,3,-2,-9),(179,-1,1,0),(212,-2,2,8),(249,1,0,5),(286,0,0,0))
sequence('neck',(1,4,1,7),(31,-2,-1,-6),(53,-2,1,-9),(96,5,-1,-7),(141,3,0,-8),(186,-1,1,3),(214,0,2,8),(252,1,0,-7),(288,0,0,-2))
sequence('head',(1,10,1,14),(19,-2,-3,8),(42,-5,-3,-12),(60,-3,0,-15),(98,10,-3,-12),(119,8,-4,-9),(141,10,-3,-12),(167,-3,0,-8),(209,-4,2,18),(240,-2,1,0),(265,4,-2,-7),(288,0,-1,-3))
sequence('clavicle.R',(1,0,0,0),(33,0,1,-1),(86,0,5,-3),(132,0,6,-2),(175,0,4,-3),(208,0,1,0),(231,0,3,-2),(280,0,0,0))
sequence('upper_arm.R',(1,-2,0,0),(32,-6,4,0),(56,-17,10,-2),(99,-50,13,-8),(136,-48,14,-7),(160,-34,22,-4),(196,-12,24,0),(223,-23,12,0),(251,-19,7,0),(284,-1,0,0))
sequence('forearm.R',(1,-2,0,0),(37,-9,0,0),(60,-20,0,4),(90,-58,0,4),(110,-65,0,2),(135,-65,0,2),(163,-51,0,4),(195,-17,0,3),(233,-52,0,7),(265,-20,0,5),(287,-2,0,0))
sequence('hand.R',(1,0,0,0),(60,9,0,-5),(91,-5,4,-6),(120,-9,0,0),(136,4,-6,3),(154,-5,-7,1),(190,3,2,0),(231,-6,6,1),(271,7,2,1),(288,0,0,0))
sequence('clavicle.L',(1,0,0,0),(92,0,-2,-2),(151,0,-3,-2),(194,0,-6,0),(232,0,-2,-3),(276,0,0,0))
sequence('upper_arm.L',(1,-2,-1,0),(51,-5,-6,1),(91,-6,-10,1),(148,-9,-13,0),(186,-24,-28,-2),(208,-25,-25,-3),(231,-24,-12,1),(256,-16,-5,0),(286,0,0,0))
sequence('forearm.L',(1,-4,0,0),(51,-15,0,0),(116,-19,0,1),(154,-24,0,-2),(188,-53,0,-1),(207,-64,0,-4),(233,-57,0,-6),(263,-25,0,-2),(285,-3,0,0))
sequence('hand.L',(1,0,0,0),(92,6,-2,0),(154,1,0,0),(194,12,5,4),(230,-7,-2,0),(262,7,-3,2),(288,0,0,0))
# Pronate locally on the shaft. Stagger each digit along its own hinge in the close shot.
for side in 'LR':
    for t,angle in ([(1,0),(68,6),(102,13),(124,6),(148,-13),(182,3),(228,8),(286,0)] if side=='R' else [(1,0),(110,-4),(186,-10),(222,4),(286,0)]):
        animate('forearm_roll.'+side,t,Quaternion((0,1,0),rad(angle)))
    for i,(finger,amt) in enumerate([('little',1.05),('ring',.96),('middle',.87),('index',.73),('thumb',.46)]):
        delay=i*2
        for joint,deg in enumerate([18,27,15],1):
            curve=[(1,.10),(41,.22),(74+delay,.68),(101+delay,.03),(114+delay,.06),(129+delay,1.),(149+delay,.025),(174,.24),(196,.065),(225+delay,.75),(249+delay,.1),(278,.18),(288,.14)]
            if side=='L':curve=[(1,.1),(55,.28),(96,.54),(150,.18),(177+delay,.57),(205+delay,.06),(228+delay,.68),(258+delay,.06),(288,.14)]
            for t,w in curve:
                animate(f'{finger}.{joint:02}.{side}',t,Quaternion((0,0,1),rad(deg*amt*w)))
rig.animation_data.action.name='BL01_Performance'
rig['Action']='BL01_Performance'
rig['测试动作']='1–288 帧为五机位表演，BL01_Range 保留原装配测试。'
# Virtual studio. A soft cyc gradient affects camera rays only, keeping the V4 lighting rig.
tree=sc.world.node_tree
mix=next(n for n in tree.nodes if n.type=='MIX_RGB')
tex=tree.nodes.new('ShaderNodeTexCoord')
dist=tree.nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE'
dist.inputs[1].default_value=(.45,.57,0.)
ramp=tree.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(.56,.68,.88,1)
ramp.color_ramp.elements[1].position=.88
ramp.color_ramp.elements[1].color=(.021,.033,.058,1.)
ramp.color_ramp.interpolation='EASE'
for nd,dx in [(tex,-1060),(dist,-860),(ramp,-660)]:nd.location=(dx,-340)
tree.links.new(tex.outputs['Window'],dist.inputs[0])
tree.links.new(dist.outputs['Value'],ramp.inputs[0])
tree.links.new(ramp.outputs[0],mix.inputs[2])
mix.inputs[1].default_value=(.176,.19,.228,1)
# One moving softbox traces the gloss on the cheek plate and carbon laminate.
soft=bpy.data.objects['Panel Long edge']
for frame,x in [(1,.77),(51,.31),(115,.52),(166,.73),(198,.46),(255,.78),(288,.63)]:
    soft.location.x=x
    soft.rotation_euler=(Vector((0,0,.82))-soft.location).to_track_quat('-Z','Y').to_euler()
    for key in ('location','rotation_euler'):soft.keyframe_insert(data_path=key,frame=frame)
cameras=bpy.data.collections.new('09   /   多机位摄影');sc.collection.children.link(cameras)
def shot(name,start,end,keys,track=False):
    data=bpy.data.cameras.new(name)
    cam=bpy.data.objects.new(name,data);cameras.objects.link(cam)
    data.sensor_fit='VERTICAL';data.sensor_height=36;data.lens=78
    data.clip_start=.01;data.clip_end=20
    cam.rotation_mode='QUATERNION'
    prev=None
    for phase,angle,elevation,height,target in keys:
        frame=round(start+(end-start)*phase)
        yaw=rad(angle);pitch=rad(elevation)
        ray=Vector((math.sin(yaw)*math.cos(pitch),-math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
        cam.location=Vector(target)+ray*(height*data.lens/data.sensor_height)
        q=(-ray).to_track_quat('-Z','Y')
        if prev and q.dot(prev)<0:q.negate()
        prev=q.copy();cam.rotation_quaternion=q
        for key in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=key,frame=frame)
    if track:
        c=cam.constraints.new('COPY_LOCATION')
        c.target=rig;c.subtarget='middle.01.R';c.use_offset=True;c.head_tail=.1
    marker=sc.timeline_markers.new(name,frame=start);marker.camera=cam
    if start==1:sc.camera=cam
    cam.hide_set(True)
shot('01  /  苏醒',1,52,[
    (0,-58,8,.485,(.008,-.01,.895)),(.5,-31,5,.556,(0,-.011,.858)),(1,-9,1,.615,(0,-.023,.817))])
shot('02  /  抬臂',53,112,[
    (0,-104,4,1.23,(-.044,-.088,.561)),(.5,-85,3,1.185,(-.043,-.147,.619)),(1,-59,2,1.155,(-.06,-.184,.639))])
shot('03  /  指序',113,154,[
    (0,-74,10,.387,(.008,.023,-.01)),(.5,-95,11,.34,(.005,.023,-.013)),(1,-116,7,.37,(.006,.02,-.013))],True)
shot('04  /  回身',155,214,[
    (0,-134,9,1.36,(-.115,-.146,.569)),(.25,-153.5,7.5,1.44,(-.105,-.092,.57)),(.5,-173,6,1.43,(-.031,-.024,.57)),(.75,-192,4,1.42,(.070,-.048,.57)),(1,-211,2,1.32,(.119,-.09,.571))])
shot('05  /  归位',215,288,[
    (0,42,8,1.49,(0,-.075,.563)),(.48,16,4,1.399,(0,-.051,.568)),(1,-4,1,1.31,(0,0,.552))])
# Avoid extrapolation past the clip ends. Smooth tangents at interior keys.
for owner in [rig,soft,*cameras.objects]:
    action=owner.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:
                        key.interpolation='BEZIER'
                        key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'
sc.frame_set(1)
sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPTIX'
sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=8;sc.cycles.transmission_bounces=5
sc.render.use_persistent_data=True
sc.render.image_settings.color_depth='8'
sc.render.filepath='//cache/film/'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'BL01_多视角动作.blend'),compress=True,relative_remap=False)
