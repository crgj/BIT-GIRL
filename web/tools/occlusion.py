"""Bake cosine-weighted rest visibility over the complete authored geometry via GL depth maps."""
from pathlib import Path
import numpy as np, json, sys
W=Path(__file__).resolve().parents[1]
cache=W.parent/'BL01_Rig/cache'
sys.path.insert(0,str(cache/'ao_deps'))
import moderngl as gl
D=cache/'v4-web'
meshes=json.loads((W/'assets/v4/scene.json').read_text('utf8'))['meshes']
ctx=gl.create_standalone_context(require=430)
print(ctx.info['GL_RENDERER'],flush=True)
vs="""#version 430
in vec3 p;
uniform mat3 view;
void main(){gl_Position=vec4(view*(p-vec3(0,0,.554)),1);}
"""
shader=ctx.program(vertex_shader=vs,fragment_shader='#version 430\nvoid main(){}')
sample=ctx.compute_shader("""#version 430
layout(local_size_x=128) in;
layout(std430,binding=0) readonly buffer Positions {vec4 pos[];};
layout(std430,binding=1) readonly buffer Normals {vec4 norm[];};
layout(std430,binding=2) buffer Visibility {vec2 sky[];};
uniform mat3 view;
uniform sampler2D depths;
void main(){
 uint i=gl_GlobalInvocationID.x;
 if(i>=pos.length())return;
 vec3 d=view*norm[i].xyz;
 float cosT=-d.z*.62;
 if(cosT<=0.)return;
 vec3 q=(view*(pos[i].xyz-vec3(0,0,.554)))*.5+.5;
 float gap=(q.z-textureLod(depths,q.xy,0.).r)*1.24;
 float bias=.00022+.00017/max(cosT,.15);
 float lit=1.-smoothstep(bias,bias+.00048,gap);
 sky[i]+=vec2(lit*cosT,cosT);
}
""")
tex=ctx.depth_texture((3072,3072))
tex.compare_func='';tex.filter=(gl.NEAREST,gl.NEAREST)
fbo=ctx.framebuffer(depth_attachment=tex)
ctx.enable(gl.DEPTH_TEST)
objects=[]
for i,m in enumerate(meshes):
    def padded(tag):
        a=np.fromfile(D/f'{i}.{tag}','f').reshape(-1,3)
        return ctx.buffer(np.pad(a,((0,0),(0,1))).astype('f'))
    v=padded('pos')
    n=padded('norm')
    index=ctx.buffer((D/f'{i}.tri').read_bytes())
    geom=ctx.vertex_array(shader,[(v,'3f 4x','p')],index)
    ao=ctx.buffer(np.zeros((m['vertices'],2),'f'))
    objects.append((geom,v,n,ao))
count=72
for k in range(count):
    a=np.pi*(3.-np.sqrt(5.))*k
    z=1-(2.*k+1)/count
    r=np.sqrt(1-z*z)
    forward=np.array([np.cos(a)*r,np.sin(a)*r,z])
    right=np.array([-np.sin(a),np.cos(a),0.])
    m=np.stack([right,np.cross(forward,right),forward]).T.astype('f')/.62
    shader['view'].write(m.tobytes());sample['view'].write(m.tobytes())
    fbo.use();fbo.clear(depth=1)
    for geom,v,n,ao in objects:geom.render()
    tex.use(location=0)
    for (_,v,n,ao),info in zip(objects,meshes):
        v.bind_to_storage_buffer(0);n.bind_to_storage_buffer(1);ao.bind_to_storage_buffer(2)
        sample.run((info['vertices']+127)//128)
    ctx.memory_barrier()
    if (k+1)%8==0:
        ctx.finish()
        print(k+1,flush=True)
for i,(_,_,_,data) in enumerate(objects):
    lit,both=np.frombuffer(data.read(),dtype='f').reshape(-1,2).T
    ao=np.clip(lit/np.maximum(.01,both),0.,1.)
    if meshes[i]['vertices']>200000:print(i,np.percentile(ao,[10,50,90]))
    np.rint(255*ao).astype('u1').tofile(D/f'{i}.ao')
