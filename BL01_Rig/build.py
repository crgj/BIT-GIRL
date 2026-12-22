"""Create a self-contained Blender character from the clipped pair and production shaders."""
import bpy,numpy as np,math,sys,time,json
from mathutils import Vector,Matrix,Quaternion
from pathlib import Path
D=Path(__file__).resolve().parent
C=D/'cache'; sys.path.insert(0,str(D))
from fit import pack_weights,quantize
from contour import thorax,carbon_patch
from couplings import add_terminals
from mechanics import hands,make_bones,dorsal
from trim import surfaces,bands,finish_fields

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.name='BL-01  |  白翎'
sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='MILLIMETERS'
def group(name):
    col=bpy.data.collections.new(name); sc.collection.children.link(col)
    return col
control=group('00   /   骨骼控制')
body=group('01   /   躯干与双臂')
head=group('02   /   高精头部')
junction=group('03   /   颈部接口')
circuits=group('04   /   冷光循环')
studio=group('05   /   渲染与检视')
finish=group('06   /   表面微印与纤丝')
details=np.load(C/'detail.npz')
palette={'PF':(.69,.705,.74),'02':(.8,.82,.84),'03':(.042,.05,.068),'04':(.027,.032,.045),'05':(.006,.008,.012),'06':(.11,.12,.14),'07':(.53,.57,.64),'08':(.08,.29,.58),'09':(.006,.04,.21),'10':(.018,.39,1.),'11':(.80,.76,.71),'12':(.87,.84,.81),'13':(.92,.89,.835),'21':(.66,.68,.73)}
source=D/'textures'/'BL01_materials.blend'
with bpy.data.libraries.load(str(source),link=False) as (src,dst):
    dst.materials=[n for n in src.materials if n.split(' / ')[0] in palette or n=='01F / 细瓷珠白']
mats={}
for m in dst.materials:
    k='PF' if m.name.startswith('01F') else m.name[:2]
    mats[k]=m
    m.diffuse_color=(*palette[k],1)
    m.roughness=.29 if k in ('PF','07','02') else .42
    for node in m.node_tree.nodes:
        if node.type=='TEX_IMAGE' and node.image:
            print('map',node.image.name,node.image.size[:],bool(node.image.packed_file),flush=True)
            if not node.image.packed_file:node.image.pack()
assert set(palette)==set(mats)
for k,title,rgb in [('14','雾透承力管',(.48,.55,.66)),('15','管内复合衬芯',(.129,.14,.18)),
                    ('16','烟晶椎节',(.165,.187,.23)),('17','石墨衬轴',(.074,.091,.121)),
                    ('18','指节防尘环',(.486,.495,.546))]:
    m=bpy.data.materials.new(k+' / '+title)
    m.use_nodes=True
    m.diffuse_color=(*rgb,1.)
    m.roughness=.215
    mats[k]=m
cartridges=group('07   /   掌弓与五指')
chassis=group('08   /   内衬与脊柱')
print('source materials',list(mats),flush=True)
skeleton=bpy.data.armatures.new('BL-01 | Deform')
rig=bpy.data.objects.new('BL01_RIG',skeleton);control.objects.link(rig)
rig.show_in_front=True;skeleton.display_type='OCTAHEDRAL'
rig['使用说明']='姿态模式下旋转彩色骨骼。IK 默认关闭，在前臂的 IK 约束里调节影响。'
rig['测试动作']='动作编辑器中选取 BL01_Range，1 与 96 帧回中。'
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def bone(key,base,end,parent='',deform=True):
    b=skeleton.edit_bones.new(key)
    b.head=Vector(base)*.001;b.tail=Vector(end)*.001
    b.use_deform=deform
    if parent:
        b.parent=skeleton.edit_bones[parent]
        if (b.parent.tail-b.head).length<1.e-6 and deform:b.use_connect=True
    return b
bone('root',(0,0,54),(0,0,151),'',False)
bone('pelvis',(0,0,151),(0,0,330),'root')
bone('lumbar',(0,0,330),(0,6,481),'pelvis')
bone('thorax',(0,6,481),(0,17,773),'lumbar')
bone('neck',(0,17,773),(0,10,866),'thorax')
bone('head',(0,10,866),(0,0,1061),'neck')
for side,sg in [('L',1),('R',-1)]:
    p=(168*sg,12,689);q=(217*sg,21,443);r=(257*sg,1,220)
    bone('clavicle.'+side,(25*sg,13,731),p,'thorax')
    bone('upper_arm.'+side,p,q,'clavicle.'+side)
    bone('forearm.'+side,q,r,'upper_arm.'+side)
    bone('forearm_roll.'+side,(241*sg,9,310),r,'forearm.'+side)
    bone('hand.'+side,r,(264*sg,-6,106),'forearm_roll.'+side)
    make_bones(bone,side,sg)
    bone('wrist_IK.'+side,r,(257*sg,-66,220),'root',False)
bpy.ops.object.mode_set(mode='OBJECT')
cols={name:skeleton.collections.new(name) for name in ['身体 · 头颈','左臂 · FK','右臂 · FK','腕部 · IK']}
for b in skeleton.bones:
    cat='腕部 · IK' if b.name.startswith('wrist') else '左臂 · FK' if b.name.endswith('.L') else '右臂 · FK' if b.name.endswith('.R') else '身体 · 头颈'
    cols[cat].assign(b)
    b.color.palette={'身体 · 头颈':'THEME03','左臂 · FK':'THEME04','右臂 · FK':'THEME01','腕部 · IK':'THEME09'}[cat]
    pb=rig.pose.bones[b.name];pb.rotation_mode='QUATERNION'
    pb.lock_scale=(True,)*3
    if b.use_deform:pb.lock_location=(True,)*3
    if b.name.startswith('forearm_roll.'):pb.lock_rotation=(True,False,True)
for side in ('L','R'):
    pb=rig.pose.bones['forearm.'+side]
    ik=pb.constraints.new('IK')
    ik.name='腕部牵引 / 0 FK · 1 IK'
    ik.target=rig;ik.subtarget='wrist_IK.'+side
    ik.chain_count=2;ik.use_stretch=False;ik.influence=0.
    pb.ik_stretch=0.
    rig.pose.bones['upper_arm.'+side].ik_stretch=0.
# The topology is unchanged by the armature. Preserve volume at the shoulders and neck.
deformed=[]
def skin(obj,names,w):
    obj.parent=rig
    for name,weights in zip(names,w.T):
        idx=np.flatnonzero(weights>.00001)
        if not len(idx):continue
        g=obj.vertex_groups.new(name=str(name))
        order=np.argsort(weights[idx]);idx=idx[order]
        lev=weights[idx]
        ends=np.r_[0,np.flatnonzero(lev[1:]!=lev[:-1])+1,len(idx)]
        for a,b in zip(ends[:-1],ends[1:]):
            g.add(idx[a:b].tolist(),float(lev[a]),'REPLACE')
    mod=obj.modifiers.new('关节 · 双四元数','ARMATURE');mod.object=rig
    mod.use_deform_preserve_volume=True
    deformed.append(obj)
def mesh(name,col,v,f,materials,ids=None,uv=None):
    me=bpy.data.meshes.new(name);ob=bpy.data.objects.new(name,me);col.objects.link(ob)
    me.vertices.add(len(v));me.vertices.foreach_set('co',np.ascontiguousarray(v*.001,dtype='f').ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',np.ascontiguousarray(f,dtype='i').ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*f.shape[1])
    for k in materials:me.materials.append(mats[str(k)])
    if ids is not None:me.polygons.foreach_set('material_index',ids.astype('i',copy=False))
    me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    me.update(calc_edges=True)
    if uv is not None:
        lay=me.uv_layers.new(name='UVMap',do_init=False)
        lay.data.foreach_set('uv',np.ascontiguousarray(uv,dtype='f').ravel())
    ob['finish_seed']=len(deformed)*.841+.69
    return ob
def fitted(v,scale=512):
    names,w=pack_weights(v,False)
    return names,quantize(w,scale)
def attach(ob,bone):
    skin(ob,[bone],np.ones((len(ob.data.vertices),1),'f'))
sockets=np.load(C/'sockets.npz')
for i in range(2):
    data=np.load(C/('part1.npz' if i else 'body_v3.npz'))
    v,f=details['head'] if i else data['v'],data['f']
    codes=data['types']
    labels=surfaces(data,i) if i else data['ids']
    if not i:
        v=thorax(v)
        labels[carbon_patch(v[f].mean(1))]=np.flatnonzero(codes=='03')[0]
    ob=mesh(['Body | BL-01','Head | HD'][i],[body,head][i],v,f,codes,labels,data['uv'])
    finish_fields(ob.data,v,f,codes[labels],i)
    ob['FBX source']=json.loads((C/f'in{i}.json').read_text(encoding='utf8'))['name']
    if i:
        me=ob.data
        # The source ceramic shader reads a per-vertex glaze tint and roughness.
        tint=np.ones((len(v),4),'f')
        tint[:,:3]*=np.array([1.055,1.04,1.035],'f')
        me.color_attributes.new(name='Glaze',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',tint.ravel())
        me.attributes.new('Satin','FLOAT','POINT').data.foreach_set('value',np.ones(len(v),'f')*.086)
    print('Skinning',ob.name,len(v),len(f),flush=True)
    # Quantize only the fractional blend bands, then normalize to an exact 1 per vertex.
    w=quantize(data['w'])
    skin(ob,data['bones'],w)
    if not i:
        ob.data.attributes.new('Saddle','FLOAT','POINT').data.foreach_set('value',data['bed'])
        core=mesh('Frame | 透光内衬',chassis,thorax(data['inside']),data['inner_faces'],['15'])
        core.data.attributes.new('Course','FLOAT','POINT').data.foreach_set('value',data['course'])
        core.data.attributes.new('WallIndex','INT','POINT').data.foreach_set('value',data['parents'].astype('i'))
        skin(core,*fitted(data['inside'],8192))
        seat_names=data['bones']
        seat_weights=w[sockets['anchors']]
        add_terminals(mesh,skin,finish,sockets['ports'],v[sockets['anchors']],seat_names,seat_weights)
        for side in 'LR':
            cover=sockets[side+'_v']
            cap=mesh('Cap.'+side+' | 整体碳纤肩壳',body,cover,sockets[side+'_f'],['03'])
            skin(cap,*fitted(cover))
        dorsal(data['spine'],mesh,skin,chassis,fitted)
    del data,v,f,w
hands(mesh,skin,cartridges)
def revolve(name,profile,key):
    # Elliptical bearing profiles with rolled edges. Units in millimetres.
    a=np.arange(144)*2*np.pi/144
    v=[];f=[]
    for j,(h,rx,ry) in enumerate(profile):
        v.extend(np.c_[rx*np.cos(a),12+ry*np.sin(a),h*np.ones(len(a))])
        for i in range(len(a)):
            u=j*len(a);l=(j+1)%len(profile)*len(a);r=(i+1)%len(a)
            f.append([u+i,u+r,l+r,l+i])
    o=mesh(name,junction,np.array(v),np.array(f),[key])
    attach(o,'neck')
def ring(name,h,r,s,height,key):
    bevel=min(.58,height*.27)
    path=[(h-height*.5,r-1.25,s-1.25),(h-height*.5,r-bevel,s-bevel),(h-height*.5+bevel,r,s),(h+height*.5-bevel,r,s),(h+height*.5,r-bevel,s-bevel),(h+height*.5,r-1.25,s-1.25)]
    revolve(name,path,key)
revolve('N01 | 承力过渡座',[(813,2,2),(813,53,39),(819,58,45),(823,59,46),(831,57.2,45),(836,54,39),(839,46,32),(839,2,2)],'04')
ring('N02 | 下承圈',821,60.8,48,5.4,'21')
ring('N03 | 止水垫',825,60.0,47.5,2.2,'05')
ring('N04 | 光导',827,59.7,47.2,1.7,'10')
ring('N05 | 上扣环',830.6,59.1,46.5,5,'06')
ring('N06 | 端唇',834.4,56.3,42.8,2.5,'02')
def route_weights(path,high):
    if high!='bridge':return pack_weights(path,high)
    n,w=pack_weights(path,False)
    hn,hw=pack_weights(path,True)
    top=path[:,2]>=837.
    n=list(n)+['head']
    w=np.c_[w,np.zeros(len(path),'f')]
    w[top]=0.
    for j,key in enumerate(hn):w[top,n.index(key)]=hw[top,j]
    return n,w
def hose(name,path,r,key,high,inward):
    # Concentric optical tube and varying liquid core. Only a rear annular sector forms the dark cradle.
    n=len(path)
    t=np.gradient(path,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)
    u=inward-np.sum(t*inward,axis=1,keepdims=True)*t
    u/=np.linalg.norm(u,axis=1,keepdims=True)
    b=np.cross(t,u)
    if key=='09':
        a=np.linspace(-1.535,1.535,21)
        angle=np.r_[a,a[::-1]];radius=np.r_[np.full(len(a),1.139),np.full(len(a),1.035)]*r
    else:
        angle=np.arange(32)*math.tau/32;radius=np.full(len(angle),r)
    cnt=len(angle)
    circle=u[:,None,:]*np.cos(angle)[None,:,None]+b[:,None,:]*np.sin(angle)[None,:,None]
    factor=1.
    if key=='10':
        s=np.linspace(0,1,n)
        factor=(1.+.037*np.sin(17*s)+.027*np.cos(39*s+.3))[:,None,None]
    v=(path[:,None,:]+factor*radius[None,:,None]*circle).reshape(-1,3)
    ids=np.arange(n*cnt).reshape(n,cnt)
    f=np.stack([ids[:-1],np.roll(ids[:-1],-1,1),np.roll(ids[1:],-1,1),ids[1:]],axis=-1).reshape(-1,4)
    o=mesh(name,circuits,v,f,[key])
    names,weights=route_weights(path,high)
    skin(o,names,np.repeat(weights,cnt,axis=0))
    o['radius_mm']=r
# Bevelled translucent ferrules seat the blue channels in the armour.
# Build in the local tangent frame with a small radial clearance for the optical wall.
ferrules=[]
def sleeve(path,loc,r):
    direction=np.gradient(path,axis=0)[loc]
    direction/=np.linalg.norm(direction)
    u=np.cross(direction,[0,1.,0.]);u/=np.linalg.norm(u)
    b=np.cross(direction,u)
    n=28;angle=math.tau*np.arange(n)[:,None]/n
    circle=np.cos(angle)*u+np.sin(angle)*b
    h=1.12*r
    profile=[(-h,r+.08),(-h,r+.72),(-h+.42,r+1.25),(h-.42,r+1.25),(h,r+.72),(h,r+.08)]
    shell=np.vstack([path[loc]+z*direction+rad*circle for z,rad in profile])
    ferrules.append(shell)
def sleeve_mesh():
    v=np.vstack(ferrules)
    index=np.arange(len(v)).reshape(len(ferrules),6,28)
    sweep=np.roll(index,-1,axis=2)
    f=np.stack([index,sweep,np.roll(sweep,-1,axis=1),np.roll(index,-1,axis=1)],axis=-1).reshape(-1,4)
    o=mesh('蓝管 | 透光束箍',finish,v,f,['07'])
    o.data.attributes.new('Sleeve','FLOAT','POINT').data.foreach_set('value',np.ones(len(v),'f'))
    names,weights=pack_weights(v,False)
    # Only the clamps on the upper head use head/neck blend instead of body weights.
    high=v[:,2]>837
    hn,hw=pack_weights(v[high],True)
    weights=np.c_[weights,np.zeros(len(v),'f')]
    names=list(names)+['head']
    weights[high]=0
    for j,n in enumerate(hn):weights[high,names.index(n)]=hw[:,j]
    skin(o,names,quantize(weights))
for label in details.files:
    if not label.startswith(('B_','H_')):continue
    path=details[label]
    high=label.startswith('H_')
    radius=4.86 if not high else 4.24
    inward=np.array([0.,1.,0.])
    if high and 'temple' in label:inward=np.array([-1. if label.endswith('L') else 1.,0.,0.])
    if 'back' in label or 'nape' in label or 'rear_neck' in label or 'dorsal' in label:inward*=-1
    sites=[.15,.48,.83] if high or 'neck' in label else [.1,.89]
    path=path-inward*.95
    # Return the existing arm leads inside the humeral carrier below the shoulder cover.
    if 'upper' in label or 'dorsal_arm' in label:
        q=np.clip((path[:,2]-610.)/31.,0.,1.)
        path+=(q*q*(3.-2.*q))[:,None]*inward*21.
    # Route the optical tubing below the broad joint cuffs without sharp bends.
    if any(c in label for c in ('upper','fore','dorsal')):
        z=path[:,2]
        seat=506. if ('upper' in label or label.endswith(('arm_R','arm_L'))) else 246.8
        relief=10.4*np.exp(-.5*((z-seat)/13.5)**2)
        path+=relief[:,None]*inward
    for at in sites:sleeve(path,round((len(path)-1)*at),radius*1.14)
    hose(label+' | 靛蓝护槽',path,radius,'09',high,inward)
    hose(label+' | 管壁',path,radius,'08',high,inward)
    hose(label+' | 蓝芯',path,radius*.785,'10',high,inward)
# The lateral pair clears the bearing on both sides at every axial station.
# Y follows the side plate, X is constrained by the swept bearing radius.
for sign,label in [(-1,'H_bridge_R'),(1,'H_bridge_L')]:
    h=np.linspace(749.,902.,108)
    stations=[749,762,782,798,812,821,831,839,853,868,890,902]
    def curve(values):
        series=np.interp(h,stations,values)
        for _ in range(7):series[1:-1]=.25*(series[:-2]+series[2:])+.5*series[1:-1]
        return series
    xx=curve([49,72,61,60,65.5,67.7,67.6,66.3,58.3,54,60,48])
    yy=curve([0,3,5,7,8,8.7,9.4,10,12,17,28,32])
    path=np.column_stack([xx*sign,yy,h])
    inward=np.array([-1.*sign,0.,0.])
    radius=6.35
    for at in (789.,856.,884.):sleeve(path,int(abs(h-at).argmin()),radius*1.14)
    for title,ratio,key in [('靛蓝护槽',1.,'09'),('管壁',1.,'08'),('蓝芯',.802,'10')]:
        hose(label+' | '+title,path,radius*ratio,key,'bridge',inward)
sleeve_mesh()
bands(np.load(C/'part0.npz')['v'],mesh,skin,finish)
for i,title in enumerate(['肩部 | BL-01 反白','颞侧 | BL-01 墨色']):
    v=details['stamp1'] if i else sockets['stamp']
    mark=mesh(title,finish,v,details['tri1'] if i else sockets['tri'],['05' if i else '02'])
    skin(mark,*(pack_weights(v,True) if i else fitted(v)))
def strands(lines,gauge):
    cnt=5
    t=np.gradient(lines,axis=1)
    t/=np.linalg.norm(t,axis=2,keepdims=True)
    u=np.cross(t,[0.,1.,0.]);u/=np.linalg.norm(u,axis=2,keepdims=True)
    b=np.cross(t,u)
    angles=np.arange(cnt)[:,None]*math.tau/cnt
    v=lines[:,:,None]+gauge[:,:,None,None]*(u[:,:,None]*np.cos(angles)+b[:,:,None]*np.sin(angles))
    ids=np.arange(v.size//3).reshape(*lines.shape[:2],cnt)
    ring=np.roll(ids,-1,axis=2)
    f=np.stack([ids[:,:-1],ring[:,:-1],ring[:,1:],ids[:,1:]],axis=-1).reshape(-1,4)
    # Preserve a continuous finish per strand, from the root to the tip.
    classes=np.digitize(gauge.mean(1),np.quantile(gauge.mean(1),[.16,.84]))
    obj=mesh('胸腹 | 透光单丝',finish,v.reshape(-1,3),f,['11','12','13'],np.repeat(classes,(ids.shape[1]-1)*cnt))
    obj['bundle_count']=int(details['clusters'])
    obj['strand_count']=len(lines)
    obj.data.attributes.new('Filament','FLOAT','POINT').data.foreach_set('value',np.repeat(details['tones'].reshape(-1),cnt))
    names,w=pack_weights(lines.reshape(-1,3),False)
    assert list(names)==list(seat_names)
    w=quantize(w).reshape(*lines.shape[:2],len(names))
    for col,step in enumerate((1,-1)):
        along=w[:,::step]
        fixed=seat_weights[sockets['groups'][:,col],None,:]
        along[:,:3]=fixed
        for t in range(3,7):
            # Blend in the elastic section only and retain the four-link FBX limit.
            mix=(t-2.)/5.
            blended=(1.-mix)*fixed[:,0]+mix*along[:,t]
            discard=np.argpartition(blended,-4,axis=1)[:,:-4]
            np.put_along_axis(blended,discard,0.,axis=1)
            along[:,t]=quantize(blended/blended.sum(1,keepdims=True))
    skin(obj,names,np.repeat(w.reshape(-1,len(names)),cnt,axis=0))
strands(sockets['lines'],sockets['gauge'])
from surfaces import configure
configure(mats)
print('model complete',flush=True)
exec(compile((D/'stage.py').read_text(encoding='utf-8-sig'),'stage.py','exec'))
