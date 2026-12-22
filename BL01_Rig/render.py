import bpy,pathlib,sys
from mathutils import Vector
D=pathlib.Path(__file__).resolve().parent
sc=bpy.context.scene
rig=bpy.data.objects['BL01_RIG']
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
args=sys.argv[sys.argv.index('--')+1:]
sys.path.insert(0,str(D))
from optics import optix
optix(sc)
if args[0]=='test':
    from surfaces import configure,light
    mats={m.name[:2] if not m.name.startswith('01F') else 'PF':m for m in bpy.data.materials}
    configure(mats);light(sc)
    args=args[1:]
sc.render.use_persistent_data=True
sc.cycles.use_denoising=True
sc.cycles.samples=int(args[0])
sc.cycles.max_bounces=8;sc.cycles.transparent_max_bounces=10;sc.cycles.transmission_bounces=6
sc.render.resolution_percentage=100
rig.animation_data_create();rig.animation_data.action=bpy.data.actions['BL01_Range']
# Orthographic camera windows in metres, matched to sections 01–06 of the standards PDF.
windows={'Hinge':('Profile',(-.256,-.009,.069),.168),'Root':('Front',(0,-.119,.608),.153),
         'Camber':('Profile',(0,-.055,.59),.454),'Cap':('Profile',(-.18,.008,.700),.25),
         'Flex':('Profile',(0,0,0),.316),'Fingers':('Profile',(0,0,.126),.318),'Spine':('Back',(0,0,.504),.72),
         'Rail':('Front',(0,0,.699),.34),'Temple':('Profile',(0,-.02,.97),.38),'Chest':('Front',(0,0,.607),.426),
         'Nape':('Back',(0,0,.751),.477),'Shoulder':('Profile',(0,.002,.581),.432),
         'Hip':('Front',(0,0,.316),.443),'Hand':('Profile',(0,0,.148),.41)}
for arg in args[1:]:
    key,fr,width,height,filename=arg.split(',')
    if key in windows:
        base,centre,size=windows[key]
        cam=bpy.data.objects[base].copy()
        cam.data=cam.data.copy()
        sc.collection.objects.link(cam)
        cam.location=Vector(centre)+cam.rotation_euler.to_matrix()@Vector((0.,0.,3.))
        cam.data.ortho_scale=size
        sc.camera=cam
    else:sc.camera=bpy.data.objects[key]
    sc.frame_set(int(fr))
    sc.render.resolution_x=int(width);sc.render.resolution_y=int(height)
    if key in ('Hinge','Camber','Cap'):
        direction={'Hinge':(-2.12,-1.4,-.18),'Camber':(-2.3,-1.94,.37),'Cap':(-2.9,-.87,.74)}[key]
        cam.location=Vector(centre)+Vector(direction)
        cam.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
    if key=='Fingers':
        # Negative X shows the robot's right hand. The orthographic tilt reveals the opposing thumb.
        target=Vector((-.249,-.005,.124))
        cam.location=target+Vector((-2.3,-1.19,.134))
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    if key=='Flex':
        deps=bpy.context.evaluated_depsgraph_get()
        hand=next(o for o in sc.objects if o.name.startswith('Hand.R')).evaluated_get(deps)
        moved=rig.pose.bones['hand.R'].matrix@rig.data.bones['hand.R'].matrix_local.inverted()
        target=sum((hand.matrix_world@Vector(p) for p in hand.bound_box),Vector())/8.
        cam.location=target+moved.to_3x3()@Vector((-1.3,-2.2,-.74))
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    if key=='Action':
        deps=bpy.context.evaluated_depsgraph_get()
        pts=[o.matrix_world@Vector(p) for o in [bpy.data.objects[n].evaluated_get(deps) for n in ['Body | BL-01','Head | HD']] for p in o.bound_box]
        sc.camera.location.x=0.;sc.camera.location.y=-3.
        sc.camera.location.z=(max(v.z for v in pts)+min(v.z for v in pts))*.5
        sc.camera.rotation_euler=(1.5707963268,0,0)
        sc.camera.data.ortho_scale=max(1.25,(max(v.z for v in pts)-min(v.z for v in pts))*1.1,2*max(abs(v.x) for v in pts)*int(height)/int(width)*1.08)
    sc.render.filepath=str(D/'renders'/(filename+'.png'))
    pathlib.Path(sc.render.filepath).parent.mkdir(exist_ok=True,parents=True)
    print('RENDER',sc.frame_current,sc.camera.name,sc.render.filepath,flush=True)
    bpy.ops.render.render(write_still=True)
