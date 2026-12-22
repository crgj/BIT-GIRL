"""Blender 5.1 · DIT optics. One unit is 1 mm. Rebuild from current master decals."""
from pathlib import Path
import bpy, sys, json, math
from math import pi, sin, cos, tanh, sqrt
from mathutils import Vector, Quaternion
ROOT=Path(__file__).resolve().parents[1]
source=json.loads((ROOT/'材質/materials.json').read_text('utf8'))
draft='draft' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
def device():
    pref=bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX','CUDA','HIP','METAL'):
        try:
            pref.compute_device_type=kind
            pref.refresh_devices()
            if any(d.type==kind for d in pref.devices):
                for d in pref.devices:d.use=d.type==kind
                return 'GPU'
        except (TypeError,RuntimeError):pass
    return 'CPU'
renderer=device()
def paint(key,colour,rough=.35,metal=0,emit=0):
    m=bpy.data.materials.new(key)
    m.use_nodes=True
    m.diffuse_color=(*colour,1)
    m['tile']=1.
    bs=m.node_tree.nodes.get('Principled BSDF')
    for target,value in [('Base Color',(*colour,1)),('Metallic',metal),('Roughness',rough),
                         ('Emission Color',(*colour,1)),('Emission Strength',emit)]:
        bs.inputs[target].default_value=value
    return m
def connect(m,path,field,y):
    tree=m.node_tree
    link=tree.links.new
    p=tree.nodes.get('Principled BSDF')
    t=tree.nodes.new('ShaderNodeTexImage')
    t.location=(-770,y)
    t.image=bpy.data.images.load(str(path),check_existing=True)
    t.label=path.stem
    if field!='Base Color': t.image.colorspace_settings.name='Non-Color'
    if field=='Normal':
        conv=tree.nodes.new('ShaderNodeNormalMap')
        conv.location=(-382,y)
        link(t.outputs['Color'],conv.inputs['Color'])
        link(conv.outputs['Normal'],p.inputs['Normal'])
    elif field=='Height':
        t.label='Optional displacement · '+str(m['height_mm'])+' mm'
    else:link(t.outputs['Color'],p.inputs[field])
    return t
def library(item):
    m=paint(item['id']+' '+item['name'],(.43,.47,.53),metal=item['metallic'])
    m.use_fake_user=True
    m['tile']=item['repeat_mm']
    for key in ['height_mm','height_midlevel']:m[key]=item[key]
    for i,(suffix,field) in enumerate([('Color','Base Color'),('Roughness','Roughness'),('NormalGL','Normal'),('Height','Height'),('Opacity','Alpha')]):
        if suffix=='Opacity' and not item['extra']:continue
        connect(m,ROOT/'材質'/item['id']/(suffix+'.png'),field,480-310*i)
    return m
materials={it['id']:library(it) for it in source}
black=paint('Overmould',(.008,.010,.014),.43)
ebony=paint('Obsidian lacquer',(.004,.007,.012),.129,.31)
metal=paint('Edge · nickel',(.29,.34,.4),.21,.93)
char=paint('Ceramic · onyx',(.009,.013,.019),.377,.08)
char.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.18
inner=paint('Baffle',(.002,.003,.004),.82)
blue=paint('Fibre · core',(.16,.49,1),.19,.08,5.8)
smoke=paint('Fibre · surround',(.009,.048,.112),.19,.49)
def obj(name,block):
    ob=bpy.data.objects.new(name,block)
    sc.collection.objects.link(ob)
    return ob
def surface(x,y):
    return 8-.0032*x*x-.0016*y*y
def mesh(name,mat,verts,faces,uv):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.materials.append(mat)
    layer=data.uv_layers.new(name='Surface UV')
    order=[i for face in faces for i in face]
    layer.data.foreach_set('uv',[v for idx in order for v in uv[idx]])
    data.polygons.foreach_set('use_smooth',[True]*len(faces))
    data.update()
    return obj(name,data)
def grid(name,mat,nx,ny,sample,texture=False,offset=(0,0)):
    vertices=[];uv=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u=i/nx;v=j/ny
            x,y,lift=sample(u,v)
            vertices.append((x,y,surface(x,y)+lift))
            uv.append((u,v) if texture else ((x-offset[0])/mat['tile']+.5,(y-offset[1])/mat['tile']+.5))
    faces=[(k,k+1,k+nx+2,k+nx+1) for j in range(ny) for k in range(j*(nx+1),j*(nx+1)+nx)]
    return mesh(name,mat,vertices,faces,uv)
def edge(y):
    return 4+7.5*tanh(y/19)-.096*y
def ribbon(name,material,x0,x1,height,r=.2,offset=(0,0)):
    # Quarter-round machined edges with a vertical return below the adjacent panel.
    half=10
    mid=max(6,int((x1-x0)/1.75))
    steps=mid+2*half
    def sample(u,v):
        k=round(steps*u);y=(v-.5)*218
        if k<half or k>steps-half:
            ang=min(k,steps-k)*pi/2/half
            inset=r*(1-cos(ang))
            x=x0+inset if k<half else x1-inset
            h=height-r*(1-sin(ang))
        else:
            x=x0+r+(x1-x0-2*r)*(k-half)/mid
            h=height
        return (edge(y)+x,y,h)
    return grid(name,material,steps,182,sample,offset=offset)
def tablet(name,x,y,w,h,lift,radius,bevel,thick,material,bend=False):
    # Rounded perimeter sweeps inward to keep the face flush with the optical shell.
    verts=[];uv=[];faces=[];count=128
    def put(X,Y,h):
        X+=x+(edge(Y+y) if bend else 0)
        Y+=y
        verts.append((X,Y,surface(X,Y)+lift+h))
        uv.append((X/material['tile'],Y/material['tile']))
    for idx in range(24):
        angle=(idx-1)/7*pi/2
        shrink=1 if idx<=8 else (24-idx)/16
        z=-thick if idx==0 else (bevel*(sin(angle)-1) if idx<=8 else 0)
        b=0 if idx==0 else (bevel*(1-cos(angle)) if idx<=8 else bevel)
        for q in range(4):
            for i in range(32):
                theta=(q+min(i/15,1))*pi/2
                t=max(0,i-15)/17
                dx=[1,-1,-1,1];dy=[1,1,-1,-1]
                xdir=dx[q]*(1-t)+dx[(q+1)%4]*t
                ydir=dy[q]*(1-t)+dy[(q+1)%4]*t
                X=(xdir*(w/2-radius)+(radius-b)*cos(theta))*shrink
                Y=(ydir*(h/2-radius)+(radius-b)*sin(theta))*shrink
                put(X,Y,z)
        if idx:
            for i in range(count):
                p=(idx-1)*count+i
                u=(idx-1)*count+(i+1)%count
                faces.append((p,u,u+count,p+count))
    last=len(verts)-count
    put(0,0,0)
    for i in range(count):
        faces.append((last+i,last+(i+1)%count,last+count))
    return mesh(name,material,verts,faces,uv)
def decal(name,path,x,y,w,lift):
    m=paint(name,(.91,.93,.98),.37)
    t=connect(m,ROOT/(path+'.png'),'Base Color',400)
    t.extension='CLIP'
    bs=m.node_tree.nodes.get('Principled BSDF')
    m.node_tree.links.new(t.outputs['Alpha'],bs.inputs['Alpha'])
    h=w*t.image.size[1]/t.image.size[0]
    return grid(name,m,48,32,lambda u,v:(x+w*(u-.5),y+h*(v-.5),lift),True)
def look(ob,pt,roll=0):
    rot=(Vector(pt)-ob.location).to_track_quat('-Z','Y')
    ob.rotation_euler=(rot@Quaternion((0,0,1),math.radians(roll))).to_euler()
def light(name,location,aim,power,w,h,colour):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='RECTANGLE'
    data.size=w;data.size_y=h;data.color=colour
    ob=obj(name,data);ob.location=location;look(ob,aim)
def camera(pos,target,roll,lens):
    model=bpy.data.cameras.new('100 mm macro')
    ob=obj('Studio',model);ob.location=pos
    look(ob,target,roll)
    model.lens=lens
    model.dof.use_dof=True
    model.dof.focus_distance=(Vector(pos)-Vector(target)).length
    model.dof.aperture_fstop=.05
    sc.camera=ob
def chassis(dark):
    ribbon('Backing',inner,-130,130,-1.55)
    ribbon('Fabric',materials['M02' if dark else 'M01'],-125,-9.72,0,1.52)
    ribbon('Seam',black,-10.05,-8.18,.15,.62)
    ribbon('Lining',metal,-8.6,-7.57,.37,.34)
    ribbon('Case · return',black,-7.88,9.3,.61,.7)
    ribbon('Cable guide',ebony,-7.67,7.67,2.97,2.43)
    ribbon('Rim',metal,8.3,9.7,.18,.53)
    if dark:
        ribbon('Sleeve',materials['M03'],9.56,23.6,0,.6)
        ribbon('Joint',black,23.46,24.4,.4,.4)
        ribbon('Cover',materials['M05'],24.2,120,.69,.96)
    else:
        ribbon('Cover',materials['M04'],9.49,120,.27,1.64,(39,-20))
    for w,h,z,r,b,mat in [(5.3,63,3.2,2.64,.18,metal),(4.92,62.65,3.36,2.45,.19,inner),
                           (3.8,61.6,3.57,1.89,.48,smoke),(1.48,59.4,3.82,.72,.54,blue)]:
        # Long waveguide follows the curvature in y, including the two end caps.
        channel(w,h,z,r,b,mat)
    for y in [-29.4,-32,41]:
        tablet('Guide index',0,y,3.6,.61,3.19,.28,.09,.32,metal,True)
    for yc in [-40,48]:
        for r,z,mat in [(3.85,3.15,inner),(3.51,3.34,metal),(3.1,3.45,char),(1.7,3.5,inner)]:
            tablet('Fastener',0,yc,2*r,2*r,z,r-.002,.1,.34,mat,True)
    # Inset badge with a folded edge.
    x,y=-29,5
    tablet('Patch · backing',x,y,33,32,.62,2.9,.52,1.25,black)
    tablet('Patch · rim',x,y,32.1,31.1,.94,2.38,.28,.58,metal if dark else ebony)
    tablet('Patch · face',x,y,31.72,30.72,1.16,2.24,.27,.46,materials['M06'] if dark else char)
    decal('DIT crest','校徽/正式-'+('墨色' if dark else '夜光'),x,y,25.25,1.21)
    if dark:
        decal('L07','元件/墨色/D01',44,11,19,.73)
    else:
        decal('L07','元件/墨色/D01',31.5,21,18.5,.31)
    decal('Part no.','元件/'+('反白' if dark else '墨色')+'/D04',-29,-20.9,24,.09)
def channel(w,h,z,r,b,mat):
    # Place along local tangent. Rounded end caps have their own half-circle sections.
    def sweep(u,v):
        dx=abs(u-.5)*w
        cap=math.sqrt(max(0,r*r-max(0,dx-(w/2-r))**2))
        yy=(v-.5)*(h-2*r+2*cap)
        d=r-math.hypot(max(0,dx-w/2+r),max(0,abs(yy)-h/2+r))
        height=z-b+sqrt(max(0,b*b-max(0,b-d)**2))
        Y=yy+6
        return edge(Y)+(u-.5)*w,Y,height
    grid('Waveguide',mat,46,260,sweep)
def setup(dark):
    sc.name='02 Graphite' if dark else '01 Frost'
    sc.unit_settings.system='METRIC'
    sc.unit_settings.scale_length=.001
    sc.render.engine='CYCLES'
    sc.cycles.device=renderer
    sc.cycles.samples=5 if draft else 32
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=5
    sc.render.resolution_x=900 if draft else 2100
    sc.render.resolution_y=600 if draft else 1400
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.filepath='//應用/'+('石墨' if dark else '霜白')+'.png'
    sc.world=bpy.data.worlds.new('Vault')
    sc.world.color=(.082,.094,.115)
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    glare_graph=bpy.data.node_groups.new('Fibre bloom','CompositorNodeTree')
    sc.compositing_node_group=glare_graph
    glare_graph.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    render=glare_graph.nodes.new('CompositorNodeRLayers')
    render.scene=sc
    glow=glare_graph.nodes.new('CompositorNodeGlare')
    glow.inputs['Type'].default_value='Fog Glow'
    glow.inputs['Quality'].default_value='High'
    glow.inputs['Threshold'].default_value=1.6
    glow.inputs['Strength'].default_value=.48
    glow.inputs['Size'].default_value=.26
    out=glare_graph.nodes.new('NodeGroupOutput')
    render.location=(-250,170);out.location=(320,170)
    glare_graph.links.new(render.outputs['Image'],glow.inputs['Image'])
    glare_graph.links.new(glow.outputs['Image'],out.inputs['Image'])
    chassis(dark)
    if dark:camera((-64,-118,205),(-4,1,8),16,80)
    else:camera((58,-101,205),(-4,2,8),-12,81)
    light('Softbox',(-92,-54,131),(-20,0,10),113000,72,93,(.91,.96,1))
    light('Stripe',(84,81,48),(5,10,7),138000,17,145,(.72,.84,1.))
    light('Window',(-14,163,77),(0,0,7),169000,126,21,(.85,.94,1.))
    light('Strip',(101,-49,19),(7,0,3),34000,8,95,(.63,.8,1.))
    light('Foam',(-102,33,20),(-10,6,7),74400,24,93,(1.,.97,.92))
sc=bpy.context.scene
setup(False)
sc=bpy.data.scenes.new('Graphite')
setup(True)
bpy.context.window.scene=bpy.data.scenes['01 Frost']
if not draft:
    for im in bpy.data.images:
        if im.source=='FILE':im.filepath=bpy.path.relpath(im.filepath,start=str(ROOT))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.region_3d.view_perspective='CAMERA'
                space.overlay.show_overlays=False
                space.shading.color_type='MATERIAL'
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'帝京理工-材質.blend'),relative_remap=False,compress=True)
for sc in bpy.data.scenes:
    bpy.context.window.scene=sc
    if draft: sc.render.filepath=str(Path(sys.argv[-1])/(sc.name+'.png'))
    bpy.ops.render.render(write_still=True,scene=sc.name)
