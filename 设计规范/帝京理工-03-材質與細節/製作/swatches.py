"""Render six curved samples in memory. Run on the saved project. Do not save over it."""
import bpy,json,math
from mathutils import Vector
from pathlib import Path
root=Path(bpy.data.filepath).parent
dest=root/'應用/樣片'
dest.mkdir(exist_ok=True)
scene=bpy.data.scenes.new('Sample')
bpy.context.window.scene=scene
scene.render.engine='CYCLES'
scene.cycles.samples=10
scene.cycles.device='CPU'
scene.render.resolution_percentage=100
scene.render.resolution_x=768
scene.render.resolution_y=512
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.world=bpy.data.worlds.new('Studio grey')
scene.world.color=(.085,.093,.108)
scene.view_settings.look='AgX - Medium High Contrast'
def attach(item,point):
    ob=bpy.data.objects.new(item.name,item)
    scene.collection.objects.link(ob)
    ob.location=point
    return ob
def light(power,w,h,location,tint):
    data=bpy.data.lights.new('Soft box','AREA')
    data.shape='RECTANGLE';data.size=w;data.size_y=h
    data.energy=power;data.color=tint
    ob=attach(data,location)
    ob.rotation_euler=(-Vector(location)).to_track_quat('-Z','Y').to_euler()
light(36700,35,73,(-62,30,38),(.92,.96,1))
light(14800,7,56,(38,15,35),(.79,.9,1))
light(7900,39,54,(-11,-36,65),(1,.98,.97))
camera=bpy.data.cameras.new('Swatch')
camera.type='ORTHO'
camera.ortho_scale=28
scene.camera=attach(camera,(0,-18,71))
scene.camera.rotation_euler=(-scene.camera.location).to_track_quat('-Z','Y').to_euler()
def surface():
    geom=bpy.data.meshes.new('Sample panel')
    positions=[]
    faces=[]
    for j in range(41):
        for i in range(161):
            x=i*.26-20.8;y=j*.75-15
            u=x-.28*y
            positions.append((x,y,2.4*math.cos(u*.15)-.004*y*y))
            if i<160 and j<40:
                n=i+j*161
                faces.append((n,n+1,n+162,n+161))
    geom.from_pydata(positions,[],faces)
    geom.polygons.foreach_set('use_smooth',[True]*len(faces))
    geom.uv_layers.new()
    return geom
panel=surface()
ob=attach(panel,(0,0,0))
support=panel.copy()
support.materials.append(bpy.data.materials['Baffle'])
attach(support,(0,0,-.64))
for item in json.loads((root/'材質/materials.json').read_text('utf8')):
    k=item['id'];size=item['repeat_mm']
    mat=next(m for m in bpy.data.materials if m.name.startswith(k+' '))
    offset=(.315,.675) if k=='M04' else (.5,.5)
    panel.materials.clear();panel.materials.append(mat)
    uv=panel.uv_layers.active.data
    for i,loop in enumerate(panel.loops):
        x,y,_=panel.vertices[loop.vertex_index].co
        uv[i].uv=(x/size+offset[0],y/size+offset[1])
    panel.update()
    scene.render.filepath=str(dest/(k+'.png'))
    bpy.ops.render.render(write_still=True,scene=scene.name)
