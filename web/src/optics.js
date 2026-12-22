import {T,canvasMap} from './parts.js'
import files from 'project-assets'
const std=(color,roughness=.45,metalness=.06,options={})=>new T.MeshStandardMaterial({color,roughness,metalness,...options})
export const lit=(color,intensity=1)=>new T.MeshBasicMaterial({color:new T.Color(color).multiplyScalar(intensity),toneMapped:false})
function texture(name,repeat=1,srgb=true){
 const t=new T.TextureLoader().load(files[name]);t.wrapS=t.wrapT=T.RepeatWrapping
 t.repeat.set(repeat,repeat);t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=4;return t
}
function finish(n,repeat,metal,rough){
 const p='m'+n
 const m=std(0xffffff,rough,metal,{map:texture(p+'Color',repeat),normalMap:texture(p+'NormalGL',repeat,false),roughnessMap:texture(p+'Roughness',repeat,false)})
 m.normalScale.setScalar(n===4?1.2:.6)
 if(n===3){m.alphaMap=texture('m3Opacity',repeat,false);m.alphaTest=.4}
 return m
}
// Two over, two under. All three channels share the same woven height field.
// In the anisotropy texture RG encodes the yarn direction, B its strength.
function twill(){
 const n=512,dir=[],height=new Float32Array(n*n)
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){
   const u=(i+j)/32+16,v=(j-i)/32+16
   const over=(Math.floor(u)-Math.floor(v)+32)%4<2
   const q=over?u:v,id=i+n*j
   const groove=Math.sin(Math.PI*q)**2
   height[id]=Math.pow(groove,.25)*(.88+.09*Math.sin(q*46)+.03*Math.sin(q*105))
   dir.push(over?1:-1)
 }
 const draw=mode=>{
   const map=canvasMap(n,n,c=>{
     const data=c.createImageData(n,n)
     for(let j=0;j<n;j++)for(let i=0;i<n;i++){
       const a=i+j*n,d=dir[a],h=height[a],l=22+h*42+d*6
       const du=height[j*n+(i+1)%n]-height[j*n+(i+n-1)%n],dv=height[((j+1)%n)*n+i]-height[((j+n-1)%n)*n+i]
       const rgb=mode===0?[l,l+.7,l+2]:mode===1?[128-du*100,128+dv*100,245]:[218,128+d*90,221]
       data.data.set([...rgb,255],4*a)
     }
     c.putImageData(data,0,0)
   })
   if(mode)map.colorSpace=T.NoColorSpace
   map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(6,4);map.anisotropy=8
   return map
 }
 return {map:draw(0),normalMap:draw(1),anisotropyMap:draw(2)}
}
export function materials(){
 const physical=p=>new T.MeshPhysicalMaterial(p)
 const label=name=>new T.MeshBasicMaterial({map:texture(name),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,side:T.DoubleSide})
 const M={
  fabric:finish(1,6,.1,1),knit:finish(2,7,.04,1),vent:finish(3,6,.25,1),relief:finish(4,4,.1,1),titanium:finish(5,3,.86,.9),ceramic:finish(6,6,.06,.96),
  white:std(0xcccbd1,.245,.25),face:new T.MeshPhysicalMaterial({color:0xb7b3bb,roughness:.32,clearcoat:.72,clearcoatRoughness:.059,side:T.DoubleSide}),
  nylon:physical({color:0xd0cdd4,roughness:.2,clearcoat:.55,clearcoatRoughness:.16,transmission:.33,ior:1.46,thickness:1.9,attenuationDistance:30,attenuationColor:0xbfccda}),
  glass:physical({color:0xeaf4fa,roughness:.085,transmission:.97,ior:1.485,thickness:2.1,attenuationDistance:65,attenuationColor:0xaccee5,clearcoat:.36}),
  lampGlass:physical({color:0xf3f6ff,roughness:.125,transmission:.93,ior:1.49,thickness:1.45,clearcoat:.6}),
  filament:physical({color:0xeaf3fa,roughness:.22,transmission:.62,ior:1.485,thickness:.4,sheen:.72,sheenColor:0xe1edff,anisotropy:0}),
  tubing:physical({color:0x93bbff,roughness:.12,transmission:.9,ior:1.42,thickness:.8,clearcoat:.8}),
  hinge:physical({color:0xbfc1cd,roughness:.19,clearcoat:.4,transmission:.18,thickness:1.2,ior:1.49}),
  alloy:std(0xafa8a7,.17,.86),gun:std(0x2b3039,.198,.86),dark:std(0x101724,.36,.43),seal:std(0x080d14,.6,.12),
  carbon:physical({color:0xcdcdd1,roughness:.39,metalness:.11,...twill(),anisotropy:.61,clearcoat:.52,clearcoatRoughness:.245}),
  fiber:physical({color:0xd1ced0,roughness:.55,anisotropy:0,sheen:.44,sheenColor:0xe0e8ff,sheenRoughness:.45,side:T.DoubleSide}),silk:physical({color:0xc5c3cb,roughness:.49,anisotropy:0,sheen:.5,sheenColor:0xf5f4ee,side:T.DoubleSide}),
  lip:physical({color:0x847477,roughness:.33,clearcoat:.87,clearcoatRoughness:.14,side:T.DoubleSide}),brow:std(0x837d80,.71,.03),ink:std(0x3b414e,.42,.18),lash:std(0x171921,.38,0),ice:lit(0x88e1ff,1.65),light:lit(0xf1faff,1.28),
  logo:label('crest'),head:label('head'),shoulder:label('shoulder'),
  floor:std(0x0a1115,.29,.65), wall:std(0x101a1f,.26,.73),pane:std(0x0e1619,.13,.76),
  blue:physical({color:0x001536,roughness:.13,clearcoat:.82,clearcoatRoughness:.09,emissive:0x013ba9,emissiveIntensity:1.45})
 }
 const thread=canvasMap(256,256,c=>{
    for(let i=0;i<256;i++){
      const l=Math.floor(218+19*Math.sin(i*34.61)+14*Math.sin(i*24.1))
      c.fillStyle='rgb('+l+','+l+','+l+')';c.fillRect(0,i,256,1)
    }
 })
 thread.wrapS=thread.wrapT=T.RepeatWrapping;thread.repeat.set(1,.46)
 M.yarn=physical({map:thread,color:0xfff7ff,roughness:.46,sheen:.49,sheenRoughness:.36,sheenColor:0xe9f2ff,side:T.DoubleSide})
 for(const key of ['map','normalMap','alphaMap','roughnessMap']) M.vent[key].repeat.set(1.3,.4)
 // For thin walls smaller than one sample, use premultiplied surface coverage
 // with physical Fresnel highlights. Full-volume refraction stays on lenses.
 for(const [mat,alpha] of [[M.tubing,.35],[M.filament,.57]]){
   mat.transmission=0;mat.transparent=true;mat.opacity=alpha
   mat.premultipliedAlpha=true;mat.depthWrite=false
 }
 // Resolve manufactured glass on a bounded mip range, including on small viewports.
 for(const mat of [M.glass,M.lampGlass]){
   mat.onBeforeCompile=shader=>{
     const src=T.ShaderChunk.transmission_pars_fragment.replace(
       'return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );',
       'return clamp(textureLod(transmissionSamplerMap,clamp(fragCoord.xy,vec2(.001),vec2(.999)),clamp(lod,0.,3.5)),vec4(0.),vec4(2.4));')
      shader.fragmentShader=shader.fragmentShader.replace('#include <transmission_pars_fragment>',src)
   }
 }
 M.flow={value:0};M.strength={value:.8}
 M.blue.onBeforeCompile=s=>{
   s.uniforms.time=M.flow;s.uniforms.strength=M.strength
   s.vertexShader='varying float along;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nalong=uv.x;')
   s.fragmentShader='varying float along;uniform float time;uniform float strength;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',
    'float pulse=pow(max(0.,cos(13.*along-time)),9.);totalEmissiveRadiance = strength*(vec3(.001,.048,.88)+pulse*vec3(.026,.45,2.25));')
 }
 for(const [key,value] of Object.entries(M))if(value.isMaterial)value.name=key
 M.carbon.normalScale.setScalar(.19);M.carbon.clearcoat=.28;M.carbon.roughness=.48
 M.ceramic.color.setHex(0xb8afad);M.ceramic.metalness=.42;M.ceramic.roughness=.48;M.relief.metalness=.46;M.titanium.roughness=.52

 return M
}
export function studio(renderer,scene){
 const env=new T.Scene()
 env.background=new T.Color(0x06080a)
 for(const [x,y,z,w,h,power,color] of [[-3,4,4,1.4,2.25,4,0xfff5ea],[-1,4,2,1.25,3.3,16,0xf9faff],[.6,4,2,.75,2.1,11,0xffffff],[3.4,4,-.4,.78,2.5,24,0xe7edff],[4,4,.54,.85,2.5,27,0xe7edff],[3,2,-5,.62,6,18,0xc8d7ff],[1,-1,4,3,.14,2.5,0xffe5cc],[3,2.6,3,.16,4.4,16,0xf4feff],[-3,1.4,-1,.23,4,23,0xbad8ff],[-1,.5,5,.38,3,9,0xc4dfff],[2.8,3.8,4,.36,5,8,0xf2fcff],[-5,1,-1,1,5,5,0x8cb0ca],[4,1,2,1,6,3,0xb9dbff],[0,6,-1,4.5,1.2,4,0xebf5ff],[1,1,-6,6,4,2,0x99bad3],[-4,-1,-2,.5,6,3,0xd3e2ff],[0,-5,3,4,2,.19,0x9ba7b4]]){
  const panel=new T.Mesh(new T.PlaneGeometry(w,h),lit(color,power));panel.position.set(x,y,z);panel.lookAt(0,0,0);env.add(panel)
 }
 for(let i=0;i<55;i++){
   const a=i*2.39996,spot=new T.Mesh(new T.PlaneGeometry(.04+.13*(i%3),.18+.32*(i%7)),lit(i%4?0xe5f2ff:0xffd3b5,1.7+5*(i%4)))
   spot.position.set(6*Math.sin(a),-2+6*Math.sin(i*12),6*Math.cos(a));spot.lookAt(0,0,0);env.add(spot)
 }
 const gen=new T.PMREMGenerator(renderer)
 scene.environment=gen.fromScene(env,.008,.1,40).texture;gen.dispose()
 scene.environmentIntensity=.51;scene.background=new T.Color(0x101924)
 scene.fog=new T.FogExp2(0x182730,.000114)
 const hemi=new T.HemisphereLight(0xf7fbff,0x818996,.34);scene.add(hemi)
 function lamp(p,c,i){
   const o=new T.DirectionalLight(c,i);o.position.set(...p);o.target.position.set(0,1400,0);scene.add(o,o.target);return o
 }
 const key=lamp([350,3750,2140],0xf3f2ff,2.05)
 key.castShadow=true;Object.assign(key.shadow.camera,{left:-1620,right:1620,top:1640,bottom:-1640,near:35,far:5300})
 key.shadow.mapSize.set(2048,2048);key.shadow.normalBias=1.1;key.shadow.bias=-.00025;key.shadow.radius=2
 const rim=lamp([-760,2780,-1765],0xc8d5ff,2.7)
 const fill=lamp([1900,1150,1800],0xc5dbff,.43)
 return value=>{key.intensity=value*1.17;rim.intensity=value*1.73;fill.intensity=value*.29}
}
