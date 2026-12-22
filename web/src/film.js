import curves from '../assets/print.json' with {type:'json'}
import { T,canvasMap } from './parts.js'
import { Reflector } from 'three/addons/objects/Reflector.js'

// Soft reflection of the real light stands and workstation, resolved at reduced resolution.
export function floorMirror(scene){
 const shader={...Reflector.ReflectorShader,fragmentShader:`
   uniform sampler2D tDiffuse;
   varying vec4 vUv;
   void main(){
     vec2 st=vUv.xy/vUv.w;
     vec3 color=vec3(0.);
     for(int i=-4;i<=4;i++){
        color+=texture2D(tDiffuse,st+vec2(sin(float(i)*2.3)*0.003,float(i)*0.0037)).rgb;
     }
     gl_FragColor=vec4(.001+min(color/9.,vec3(1.7)),.45);
   }`}
 const mirror=new Reflector(new T.PlaneGeometry(8000,10000),{textureWidth:512,textureHeight:320,clipBias:.0003,multisample:0,shader})
 mirror.position.set(0,.8,-2180);mirror.rotation.x=-Math.PI/2
 mirror.material.transparent=true;mirror.material.depthWrite=false;mirror.renderOrder=-1
 scene.add(mirror)
 return mirror
}
let haloMap
export function halo(parent,x,y,z,w,h,color,opacity){
 const tex=haloMap??=canvasMap(128,256,(c,width,height)=>{
   c.scale(1,2)
   const r=c.createRadialGradient(64,64,0,64,64,64)
   r.addColorStop(0,'white');r.addColorStop(.22,'#777');r.addColorStop(.55,'#252525');r.addColorStop(1,'black')
   c.fillStyle=r;c.fillRect(0,0,128,128)
 })
 const s=new T.Sprite(new T.SpriteMaterial({map:tex,color,opacity,depthWrite:false,transparent:true,blending:T.AdditiveBlending}))
 s.position.set(x,y,z);s.scale.set(w,h,1);parent.add(s);return s
}
// Scene-linear light pyramid. Threshold just the first pass and spread bright
// sources at four distinct image scales before tonemapping the result.
function glowPyramid(renderer,type){
 const chain=Array.from({length:5},()=>new T.WebGLRenderTarget(8,8,{type,depthBuffer:false}))
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
  uniforms:{tex:{value:null},size:{value:new T.Vector2()},threshold:{value:1}},
  depthTest:false,depthWrite:false,
  vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader:`varying vec2 v;
    uniform sampler2D tex; uniform vec2 size; uniform float threshold;
    vec3 tap(float a,float b){return texture2D(tex,v+vec2(a,b)*size).rgb;}
    void main(){
      vec3 t=tap(0.,0.)*.25;
      t+=(tap(1.,1.)+tap(-1.,1.)+tap(1.,-1.)+tap(-1.,-1.))*.125;
      t+=(tap(2.,0.)+tap(-2.,0.)+tap(0.,-2.)+tap(0.,2.))*.0625;
      float lum=dot(t,vec3(.23,.67,.10));
      float peak=max(max(t.r,t.g),t.b);
      float pass=smoothstep(1.,2.13,max(lum,peak*.72));
      gl_FragColor=vec4(min(t,vec3(4.8))*mix(1.,pass,threshold),1.);
    }`
 }))
 quad.frustumCulled=false
 const p=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,0,2)
 p.add(quad)
 return {chain,update(input){
   const u=quad.material.uniforms
   for(const [i,rt] of chain.entries()){
     rt.setSize(Math.max(2,input.width>>1),Math.max(2,input.height>>1))
     u.size.value.set(1/input.width,1/input.height);u.tex.value=input.texture;u.threshold.value=i===0?1:0
     renderer.setRenderTarget(rt);renderer.render(p,camera);input=rt
   }
 }}
}
export function film(renderer,scene,cam){
 const supportsHDR=renderer.extensions.has('EXT_color_buffer_float')
 const rt=new T.WebGLRenderTarget(16,16,{type:supportsHDR?T.HalfFloatType:T.UnsignedByteType,samples:Math.min(4,renderer.capabilities.maxSamples),depthTexture:new T.DepthTexture(16,16,T.UnsignedIntType)})
 rt.texture.generateMipmaps=true
 rt.texture.minFilter=T.LinearMipmapLinearFilter
 const lut=new T.DataTexture(new Uint8Array(curves.flat()),256,4)
 lut.minFilter=lut.magFilter=T.LinearFilter
 lut.needsUpdate=true
 const post=new T.Scene(),eye=new T.OrthographicCamera(-1,1,1,-1,0,2)
 const uniforms={paper:{value:lut},usePrint:{value:1},mixing:{value:new T.Vector4()},src:{value:rt.texture},depth:{value:rt.depthTexture},pixel:{value:new T.Vector2()},focus:{value:3000},aperture:{value:1}}
 const glow=glowPyramid(renderer,rt.texture.type)
 for(let i=0;i<5;i++)uniforms["light"+i]={value:glow.chain[i].texture}
 uniforms.bloom={value:1};uniforms.grade={value:1}
 const mat=new T.ShaderMaterial({uniforms,depthTest:false,depthWrite:false,
  vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader:`varying vec2 v;
  uniform sampler2D src, depth,light0,light1,light2,light3,light4;
  uniform float bloom,grade,usePrint;
  uniform sampler2D paper;
  uniform vec4 mixing;
  vec3 printCurve(vec3 c,float y){
    vec3 p=(clamp(c,0.,1.)*255.+.5)/256.;
    return vec3(texture2D(paper,vec2(p.x,y)).r,texture2D(paper,vec2(p.y,y)).g,texture2D(paper,vec2(p.z,y)).b);
  }
  uniform vec2 pixel;
  uniform float focus,aperture;
  float distanceAt(vec2 p){return 40500./(13500.-texture2D(depth,p).r*13497.);}
  void main(){
    float z=distanceAt(v);
    float coc=aperture*clamp((abs(z-focus)/max(z,200.)-.066)*24.,0.,12.);
    float lod=log2(max(1.,coc*.66));
    vec3 a=textureLod(src,v,lod).rgb;
    float occ=0.;
    float w=1.;
    float offset=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))))*6.283;
    for(int i=0;i<28;i++){
       float f=float(i)+1.;
       vec2 dir=vec2(cos(f*2.39996+offset),sin(f*2.39996+offset))*sqrt(f/28.)*pixel;
       vec2 p=v+dir*clamp(17500./z,5.,17.);
       float dz=z-distanceAt(p);
       occ+=smoothstep(1.,10.,dz)*(1.-smoothstep(15.,95.,dz));

       if(coc>.05){
         vec2 uv=v+dir*coc;
         float visible=1.-smoothstep(.02,.22,(z-distanceAt(uv))/z);
         a+=textureLod(src,uv,lod).rgb*visible;
         w+=visible;
       }
    }
    vec3 spread=texture2D(light0,v).rgb*.06+texture2D(light1,v).rgb*.092+
       texture2D(light2,v).rgb*.155+texture2D(light3,v).rgb*.215+texture2D(light4,v).rgb*.235;
    vec3 c=(a/w)*clamp(1.-occ*.035,.38,1.)+spread*bloom;
    float lum=dot(c,vec3(.2126,.7152,.0722));
    vec3 neutral=mix(c,vec3(lum),.19);
    vec3 balance=mix(vec3(.92,1.02,.965),vec3(1.085,1.,.945),smoothstep(.055,.67,lum));
    vec3 graded=neutral*balance;
    graded=mix(graded,graded*vec3(.88,.92,.97),.84*smoothstep(.16,1.,lum));
    float r=length((v-.5)*vec2(.95,1.07));
    c=mix(c,graded,grade)*(1.-.22*smoothstep(.3,.79,r));
    gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    vec3 filmRGB=gl_FragColor.rgb;
    float luma=dot(filmRGB,vec3(.2126,.7152,.0722));
    vec3 lift=vec3(.024,.022,.019)*(1.-smoothstep(.13,.44,luma));
    float roll=smoothstep(.17,.73,luma)*(1.-smoothstep(.84,1.,luma));
    gl_FragColor.rgb+=grade*(lift-vec3(.090,.092,.096)*roll+.049*smoothstep(.82,1.,luma));
    float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))))-.5;
    gl_FragColor.rgb=clamp(gl_FragColor.rgb+grade*(vec3(.016,.022,.023)+grain*.012-.032*gl_FragColor.rgb),0.,1.);
    vec3 c0=gl_FragColor.rgb;
    vec3 calibrated=printCurve(c0,.125)*mixing.x+printCurve(c0,.375)*mixing.y+printCurve(c0,.625)*mixing.z+printCurve(c0,.875)*mixing.w;
    gl_FragColor.rgb=clamp(c0+usePrint*min(grade,1.)*(calibrated-c0),0.,1.);
  }`})
 const q=new T.Mesh(new T.PlaneGeometry(2,2),mat);q.frustumCulled=false;post.add(q)
 const size=new T.Vector2(),mirror=floorMirror(scene)
 return (focus,state)=>{
   const quality=state.quality!==false
   // Interpolate the print profiles from framing and orbit, also for free cameras.
   const span=2*focus*Math.tan(.5*cam.fov*Math.PI/180)
   const wide=T.MathUtils.smoothstep(span,1220,1860),detail=1-T.MathUtils.smoothstep(span,420,1030)
   const back=T.MathUtils.smoothstep(cam.getWorldDirection(new T.Vector3()).z,-.22,.52)
   const mid=1-detail-wide
   uniforms.mixing.value.set(detail,mid*(1-back),mid*back,wide)
   
   uniforms.usePrint.value=state.rawGrade?0:1
   renderer.toneMappingExposure=state.exposure/100
   uniforms.bloom.value=state.bloom/100;uniforms.grade.value=state.grade/100
   mirror.visible=quality&&focus>2200&&cam.position.y>20
   if(!quality){renderer.setRenderTarget(null);renderer.render(scene,cam);return}
   renderer.getDrawingBufferSize(size)
   if(rt.width!==size.x||rt.height!==size.y)rt.setSize(size.x,size.y)
   uniforms.pixel.value.set(1/size.x,1/size.y);uniforms.focus.value=focus
   uniforms.aperture.value=(.55+.79*detail+.26*mid)*state.focus/100*(state.dance?.52:1)
   renderer.setRenderTarget(rt);renderer.render(scene,cam)
   glow.update(rt)
   renderer.setRenderTarget(null);renderer.render(post,eye)
 }
}
