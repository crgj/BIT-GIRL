"""BL-01 optical finishes for Cycles. Texture fields follow rest coordinates."""
import bpy
from pathlib import Path
D=Path(__file__).resolve().parent
class Graph:
    def __init__(self,m):
        self.m=m;self.tree=m.node_tree
        self.tree.nodes.clear()
        self.output=self.node('OutputMaterial','表面输出',1120,50)
        self.p=self.node('BsdfPrincipled','介质表面',520,50)
        self.link(self.p.outputs[0],self.output.inputs[0])
        self.coord=self.node('TexCoord','静止坐标',-1360,0)
    def node(self,kind,title,x,y):
        a=self.tree.nodes.new('ShaderNode'+kind)
        a.label=title;a.location=(x,y)
        return a
    def link(self,out,inp):
        if hasattr(out,'is_output'):self.tree.links.new(out,inp)
        else:inp.default_value=out
    def surface(self,base,rough,ior,coat,polish,trans=0,spec=.5):
        for key,v in [('Base Color',base),('Roughness',rough),('IOR',ior),('Coat Weight',coat),
                      ('Coat Roughness',polish),('Transmission Weight',trans),('Specular IOR Level',spec)]:
            self.link(v,self.p.inputs[key])
    def noise(self,frequency,x,y,detail=3):
        n=self.node('TexNoise','细节频率 '+str(frequency),x,y)
        self.link(self.coord.outputs['Generated'],n.inputs['Vector'])
        n.inputs['Scale'].default_value=frequency;n.inputs['Detail'].default_value=detail
        return n.outputs['Fac']
    def ramp(self,source,stops,x,y,title):
        n=self.node('ValToRGB',title,x,y)
        r=n.color_ramp;r.elements.remove(r.elements[1])
        for i,(pos,color) in enumerate(stops):
            k=r.elements.new(pos) if i else r.elements[0]
            k.position=pos;k.color=(*color,1)
        self.link(source,n.inputs[0]);return n.outputs[0]
    def remap(self,source,lo,hi,x,y,a=.25,b=.75):
        n=self.node('MapRange','范围',x,y)
        for i,k in enumerate([source,a,b,lo,hi]):self.link(k,n.inputs[i])
        return n.outputs[0]
    def tint(self,fac,a,b,x,y):
        mix=self.node('MixRGB','光学混合',x,y)
        for i,k in enumerate([fac,a,b]):self.link(k,mix.inputs[i])
        return mix.outputs[0]
    def layer(self,x,y):
        n=self.node('LayerWeight','掠射角',x,y)
        n.inputs[0].default_value=.5
        return n.outputs['Facing']
    def relief(self,height,amount,dist,x,y):
        n=self.node('Bump','细纹法线',x,y)
        n.inputs['Distance'].default_value=dist;n.inputs['Strength'].default_value=amount
        self.link(height,n.inputs['Height']);self.link(n.outputs[0],self.p.inputs['Normal'])
        return n
    def clear(self,fac,tint):
        n=self.node('BsdfTransparent','直通光',575,330)
        n.inputs['Color'].default_value=(*tint,1)
        mix=self.node('MixShader','薄壁透光',880,30)
        for i,k in enumerate([fac,self.p.outputs[0],n.outputs[0]]):self.link(k,mix.inputs[i])
        self.link(mix.outputs[0],self.output.inputs[0])

def hardcoat(m):
    g=Graph(m)
    im=g.node('TexImage','2K 硬涂层法线 · 16 bit',-825,-220)
    im.image=bpy.data.images.load(str(D/'textures/BL01_Hardcoat_Normal_2K.png'),check_existing=True)
    im.image.colorspace_settings.name='Non-Color'
    if not im.image.packed_file:im.image.pack()
    uv=g.node('VectorMath','微纹理重复',-1060,-220);uv.operation='SCALE'
    uv.inputs['Scale'].default_value=3.8;g.link(g.coord.outputs['UV'],uv.inputs[0]);g.link(uv.outputs[0],im.inputs[0])
    n=g.node('NormalMap','切线法线 · UVMap',-385,-185)
    n.uv_map='UVMap';n.inputs['Strength'].default_value=.06;g.link(im.outputs[0],n.inputs['Color'])
    bump=g.relief(g.noise(114,-745,-590),.115,.000041,70,-250)
    g.link(n.outputs[0],bump.inputs['Normal'])
    g.link(n.outputs[0],g.p.inputs['Coat Normal'])
    grain=g.noise(46,-945,390,4)
    tint=g.ramp(grain,[(.19,(.289,.277,.327)),(.53,(.314,.301,.378)),(.84,(.408,.388,.465))],-494,512,'珠白硬塑')
    g.surface(tint,g.remap(grain,.163,.225,-156,278),1.535,.48,.089,0,.51)
    g.p.inputs['Coat IOR'].default_value=1.49
    g.p.inputs['Subsurface Weight'].default_value=.042
    g.p.inputs['Subsurface Scale'].default_value=.0007
    m.roughness=.18
def graphite(m):
    # Retain the original packed twill. Vary specular reflection without baking lamp colour.
    img=next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    g=Graph(m)
    uv=g.node('VectorMath','织纹尺度',-1100,300);uv.operation='SCALE';uv.inputs['Scale'].default_value=29.
    g.link(g.coord.outputs['Object'],uv.inputs[0])
    weft=g.node('TexImage','2 × 2 斜纹',-840,334)
    weft.image=img;weft.projection='BOX';weft.projection_blend=.28
    g.link(uv.outputs[0],weft.inputs[0]);t=weft.outputs[0]
    g.surface(g.ramp(t,[(.15,(.003,.003,.004)),(.45,(.007,.006,.0065)),(.85,(.029,.026,.025))],-352,380,'石墨光泽'),
         g.remap(t,.47,.27,0,210,.1,.92),1.42,.010,.27,0,.076)
    g.relief(t,.29,.00019,0,-55)
    m.diffuse_color=(.025,.024,.026,1)
def polymer(m,trim):
    g=Graph(m)
    field=g.noise(38,-840,480)
    if trim:
        g.surface((.505,.51,.638,1),g.remap(field,.135,.248,-255,440),1.456,.42,.088,.475,.48)
        angle=g.layer(-780,46)
        body=g.remap(angle,.19,.02,-474,56,0,1)
        sleeve=g.remap(angle,.83,.56,-467,-206,0,1)
        tag=g.node('Attribute','薄壁扣件',-785,-415)
        tag.attribute_name='Sleeve'
        fac=g.tint(tag.outputs['Fac'],body,sleeve,-128,55)
        g.clear(fac,(.96,.98,1))
    else:
        g.surface((.423,.432,.522,1),g.remap(field,.21,.34,-250,440),1.44,.31,.139,.20)
        g.p.inputs['Subsurface Weight'].default_value=.11
        g.p.inputs['Subsurface Scale'].default_value=.00088
    g.relief(g.noise(420,-680,-300),.13,.000039,0,-100)
def core_stops(haze=.027,green=.46,deep=.925):
    # Small neutral component for scattering by the liquid carrier, retaining the blue highlights.
    base=[(.18,(.0004,.005,.092)),(.39,(.005,.014,.112)),(.55,(.011,.036,.154)),
          (.623,(.016,.104,.342)),(.727,(.052,.426,.97)),(.9,(.21,.76,1.))]
    values=[]
    for k,(r,g,b) in base:
        amount=haze*min(1.,g/.027)
        values.append((k,(r+amount,g+amount*green,b*(deep if b<.4 else 1.))))
    return values
def tube(m,key):
    g=Graph(m)
    if key=='08':
        g.surface((.082,.23,.63,1),.084,1.452,.37,.058,.87,.46)
        fac=g.remap(g.layer(-432,277),.79,.115,-88,260,.01,.87)
        g.clear(fac,(.82,.939,1.))
        g.relief(g.noise(21,-560,-145),.15,.000041,24,-150)
    elif key=='09':
        g.surface((.0007,.007,.046,1),.245,1.458,.21,.156,0,.36)
        g.relief(g.noise(36,-500,110),.135,.000088,0,0)
    else:
        # Stable longitudinal signal independent of the pose and object's aspect ratio.
        xyz=g.node('VectorMath','管轴与横截面',-1100,426);xyz.operation='MULTIPLY'
        xyz.inputs[1].default_value=(1.4,1.4,10.)
        g.link(g.coord.outputs['Generated'],xyz.inputs[0])
        n=g.node('TexNoise','液芯深浅',-839,486);n.inputs['Scale'].default_value=1.25
        n.inputs['Detail'].default_value=3.4;g.link(xyz.outputs[0],n.inputs['Vector'])
        lum=n.outputs['Fac']
        blue=g.ramp(lum,core_stops(),-540,552,'靛蓝至冰蓝')
        edge=g.remap(g.layer(-585,80),0.,1.,-292,85,.035,.75)
        color=g.tint(edge,blue,(.00075,.002,.035,1),22,254)
        g.surface(color,.18,1.37,.18,.145,0,.31)
        g.link(color,g.p.inputs['Emission Color'])
        g.link(g.remap(lum,.19,2.41,38,-160,.38,.72),g.p.inputs['Emission Strength'])
        m.diffuse_color=(.003,.105,.78,1)
def milk(m,key):
    g=Graph(m)
    seed=g.node('Attribute','丝束浓度',-1020,365)
    seed.attribute_name='Filament'
    tone=seed.outputs['Fac']
    # Finer flyaways transmit more light. Thick cores retain a warmer diffuse lobe.
    trans,gloss,fill={'11':(.16,.41,.115),'12':(.085,.31,.132),'13':(.053,.29,.15)}[key]
    c=g.ramp(tone,[(.02,(.45,.407,.404)),(.39,(.772,.731,.709)),(.73,(.921,.887,.871)),(.99,(.95,.926,.918))],-533,460,'奶白丝')
    g.surface(c,g.remap(tone,.17,.34,-202,200,0,1),1.475,gloss,.121,trans,.46)
    g.clear(g.remap(tone,.092,.012,117,565,0,1),(1,.985,.96))
    g.p.inputs['Sheen Weight'].default_value=.27
    g.p.inputs['Emission Color'].default_value=(.94,.86,.965,1.)
    g.p.inputs['Emission Strength'].default_value=fill

def edge_finish(m,bright):
    # All other objects read zero from the absent attribute and retain their original response.
    tree=m.node_tree
    out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
    home=out.inputs[0].links[0].from_socket
    out.location=(1740,45)
    a=tree.nodes.new('ShaderNodeAttribute')
    a.attribute_name='CarbonField' if bright else 'ResinField'
    a.label='邻面覆盖率';a.location=(620,-890)
    fraction=tree.nodes.new('ShaderNodeMapRange');fraction.interpolation_type='SMOOTHSTEP'
    fraction.location=(1030,-770);fraction.label='连续镶边'
    fraction.inputs[1].default_value=.42
    fraction.inputs[2].default_value=.58
    tree.links.new(a.outputs['Fac'],fraction.inputs[0])
    p=tree.nodes.new('ShaderNodeBsdfPrincipled')
    p.location=(1110,-208);p.label='界面衬色'
    p.inputs['Base Color'].default_value=(.011,.011,.014,1) if bright else (.39,.4,.46,1)
    p.inputs['Roughness'].default_value=.35 if bright else .235
    p.inputs['Specular IOR Level'].default_value=.18 if bright else .42
    mix=tree.nodes.new('ShaderNodeMixShader');mix.location=(1470,15)
    for src,dst in zip([fraction.outputs[0],home,p.outputs[0]],mix.inputs):tree.links.new(src,dst)
    tree.links.new(mix.outputs[0],out.inputs[0])

def translucent_frame(mats):
    # Polarised rim and frosted sightline into the physical sub-shell.
    g=Graph(mats['14'])
    cast=g.noise(27.,-963,420)
    tint=g.ramp(cast,[(.17,(.33,.36,.41)),(.69,(.625,.64,.773)),(.91,(.72,.77,.86))],-560,520,'雾透支管')
    base=g.node('Attribute','纤维衬区',-868,160);base.attribute_name='Saddle'
    under=base.outputs['Fac']
    tone=g.tint(under,tint,(.899,.862,.842,1.),-93,549)
    g.surface(tone,g.remap(cast,.104,.247,-191,313),1.466,.45,.09,
              g.remap(under,.69,.14,-208,-471,0,1),.44)
    g.relief(g.noise(340,-767,-244),.109,.000037,45,-120)
    fac=g.remap(g.layer(-685,100),.625,.053,-355,100,0,1)
    fac=g.tint(under,fac,(.047,.047,.047,1.),102,102)
    g.clear(fac,(.964,.975,.993))
    # Serpentine inner jacket. Both station and texture coordinates are rest-space fields.
    g=Graph(mats['15'])
    station=g.node('Attribute','沿程位置',-1152,460);station.attribute_name='Course'
    phase=g.node('Math','限位节距',-930,499);phase.operation='MULTIPLY'
    g.link(station.outputs['Fac'],phase.inputs[0]);phase.inputs[1].default_value=.032
    periodic=g.node('Math','节段',-715,476);periodic.operation='FRACT'
    g.link(phase.outputs[0],periodic.inputs[0])
    band=g.ramp(periodic.outputs[0],[(.0,(.043,.048,.075)),(.046,(.05,.06,.07)),
           (.052,(.328,.339,.37)),(.118,(.37,.396,.42)),(.13,(.056,.061,.08)),
           (.167,(.055,.057,.08)),(.189,(.131,.123,.145)),(.48,(.16,.17,.204)),
           (.88,(.109,.113,.142)),(.97,(.085,.092,.122))],-404,551,'芯管与衬圈')
    field=g.noise(65.,-805,65)
    g.surface(g.tint(g.remap(field,.04,.42,-508,130),band,(.029,.034,.045,1),75,309),
              .37,1.39,.21,.206,.06,.33)
    g.relief(g.noise(289,-735,-268),.19,.000085,2,-122)
    g.clear(.32,(.96,.97,1))
    # Separate smoky shells, darker flex couplers and pearl knuckle covers.
    for key,base,trans,rough,energy in [('16',(.073,.085,.106),.152,.253,.07),
                                       ('17',(.031,.039,.056),.04,.195,.014),
                                       ('18',(.44,.454,.513),.19,.226,0.)]:
        g=Graph(mats[key])
        g.surface((*base,1.),rough,1.477,.415,.119,trans,.48)
        g.relief(g.noise(305,-714,-209),.132,.000051,0,-52)
        if energy:
            # Approximate the soft return on the back of a recessed smoked bearing.
            g.p.inputs['Emission Color'].default_value=(*base,1.)
            g.p.inputs['Emission Strength'].default_value=energy
        if key=='16':g.clear(.086,(.935,.942,.989))

def configure(mats):
    translucent_frame(mats)
    hardcoat(mats['PF']);graphite(mats['03'])
    for k in ('07','02','21'):polymer(mats[k],k!='02')
    for k in ('08','09','10'):tube(mats[k],k)
    for k in ('11','12','13'):milk(mats[k],k)
    for k in ('04','05','06'):
        g=Graph(mats[k])
        gray={'04':.013,'05':.004,'06':.031}[k]
        g.surface((gray,gray*.99,gray*1.13,1),.385,1.452,.07,.22,0,.25)
        g.relief(g.noise(345,-645,-200),.14,.00006,0,-140)
    for k in ('PF','02','07','11','13','03','04','05','06','14','16','17'):
        edge_finish(mats[k],k in ('PF','02','07','11','13','14'))
def light(sc):
    # Softboxes illuminate the white finish while narrow reflected sources define surface gloss.
    studio=bpy.data.objects['Key'].users_collection[0]
    from mathutils import Vector
    for name,energy in [('Key',34.),('Fill',12.),('Edge',43.),('Strip',18.)]:
        bpy.data.objects[name].data.energy=energy
    for key,p,w,h,power,c in [
        ('Brow',(-.39,-.68,1.57),.29,.169,8.,(1,.974,.97)),
        ('Temple',(.55,-.66,1.44),.183,.226,6.2,(.89,.933,1)),
        ('Long edge',(.68,-.36,.74),.038,1.21,8.4,(.83,.90,1.)),
        ('High silk',(-.09,.025,1.92),.87,.23,11.,(.948,.955,1.))]:
        ob=bpy.data.objects.get('Panel '+key)
        if not ob:
            la=bpy.data.lights.new('Panel '+key,'AREA')
            ob=bpy.data.objects.new('Panel '+key,la);studio.objects.link(ob)
        ob.location=p;ob.rotation_euler=(Vector((0,0,.88))-ob.location).to_track_quat('-Z','Y').to_euler()
        la=ob.data;la.shape='RECTANGLE';la.size=w;la.size_y=h;la.energy=power;la.color=c
        ob.hide_set(True)
    bg=next(n for n in sc.world.node_tree.nodes if n.type=='MIX_RGB')
    bg.inputs[1].default_value=(.24,.248,.28,1)
    bg.inputs[2].default_value=(1.456,1.569,1.94,1)
    sc.cycles.max_bounces=9;sc.cycles.transparent_max_bounces=10;sc.cycles.transmission_bounces=6
    sc.cycles.samples=96;sc.cycles.sample_clamp_indirect=4.
    sc.cycles.use_denoising=True;sc.cycles.adaptive_threshold=.012
    sc.render.image_settings.color_depth='16'
