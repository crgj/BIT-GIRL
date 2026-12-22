import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import {Actor} from './actor.js'
const vert=`varying vec2 st;
void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`
const grade=`uniform sampler2D color;
uniform float aspect, glow, gain;
uniform bool matchPlate;
uniform vec2 px;
varying vec2 st;
vec3 tap(vec2 d){
 vec4 c=texture2D(color,st+d*px);
 return c.rgb*smoothstep(.70,.98,max(c.r,max(c.g,c.b)))*c.a;
}
void main(){
 vec2 a=(st-.5)*vec2(aspect,1.)+vec2(.04,-.07);
 vec3 bg=mix(vec3(.754,.796,.849),vec3(.515,.588,.666),smoothstep(.10,1.11,length(a*vec2(.82,1.))));
 if(matchPlate){
   float radius=length(st-vec2(.45,.57));
   bg=mix(vec3(.759,.8,.862),vec3(.168,.217,.282),pow(smoothstep(0.,.88,radius),1.9));
 }
 vec4 c=texture2D(color,st);
 vec3 bloom=tap(vec2(-2,-1))+tap(vec2(2,1))+tap(vec2(-1,2))+tap(vec2(1,-2))
           +tap(vec2(-5,1))+tap(vec2(5,-1))+tap(vec2(1,5))+tap(vec2(-1,-5));
 gl_FragColor=vec4(clamp((c.rgb+bloom*.014*glow)*gain+bg*(1.-c.a),0.,1.),1.);
}`
const preset={
 front:[0,-1,.02,0,0,.553,1.23],side:[-1,0,0,0,0,.552,1.23],back:[0,1,0,0,0,.553,1.23],
 face:[-.47,-1,.042,0,-.023,.943,.405],
 chest:[-.76,-1,.19,0,-.035,.596,.511],
 palm:[-1,-.47,.11,-.25,-.005,.126,.303]
}
export class Studio extends Actor{
 constructor(container,scene){
   super(scene,new T.Scene());this.container=container
   this.cam=new T.PerspectiveCamera(28,1,.011,35)
   this.cam.up.set(0,0,1)
   const r=this.gl=new T.WebGLRenderer({powerPreference:'high-performance',alpha:false,preserveDrawingBuffer:true})
   this.gl.info.autoReset=false
   container.appendChild(r.domElement)
   const c=this.orbit=new OrbitControls(this.cam,r.domElement)
   c.enabled=false;c.minDistance=.075;c.maxDistance=7
   c.addEventListener('change',()=>this.dirty=true)
   this.target=new T.WebGLRenderTarget(1,1,{samples:Math.min(r.capabilities.maxSamples,4)})
   this.pass=new T.Scene()
   this.flat=new T.OrthographicCamera(-1,1,1,-1,0,1)
   this.image={matchPlate:{value:false},color:{value:this.target.texture},aspect:{value:1},px:{value:new T.Vector2()},glow:{value:.24},gain:{value:1}}
   this.pass.add(new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:this.image,vertexShader:vert,fragmentShader:grade,depthTest:false,depthWrite:false})))
   this.pixelRatio=Math.min(devicePixelRatio,1.6)
   this.resize()
   new ResizeObserver(()=>this.resize()).observe(this.container)
 }
 resize(){
   const {clientWidth:w,clientHeight:h}=this.container
   if(!(w*h))return
   const ratio=Math.min(this.state==='detail'?2:this.pixelRatio,Math.sqrt(3900000/(w*h)))
   this.cam.aspect=w/h;this.cam.updateProjectionMatrix()
   this.gl.setPixelRatio(ratio);this.gl.setSize(w,h)
   this.target.setSize(Math.floor(w*ratio),Math.floor(h*ratio))
   this.image.px.value.set(1/this.target.width,1/this.target.height)
   this.image.aspect.value=w/h;this.dirty=true
 }
 setLevel(name){
   const before=this.state
   super.setLevel(name)
   if(before!==this.state)this.resize()
 }
 free(){
   if(this.orbit.enabled)return
   this.orbit.enabled=true
   const focus=new T.Vector3(0,0,.63)
   const clip=this.meta.cuts.findLastIndex(c=>c.frame<=this.lastFrame+1)
   if(clip===2)this.rig.skeleton.getBoneByName('middle.01.R').getWorldPosition(focus)
   if(clip===0)focus.set(0,0,.95)
   const dist=this.cam.position.distanceTo(focus)
   this.orbit.target.copy(this.cam.getWorldDirection(new T.Vector3())).multiplyScalar(dist).add(this.cam.position)
   this.orbit.update()
 }
 view(key){
   if(key==='follow'){this.orbit.enabled=false;this.dirty=true;return}
   this.free()
   if(key==='orbit')return
   const [x,y,z,u,v,w,height]=preset[key]
   this.orbit.target.set(u,v,w)
   this.cam.fov=26;this.cam.updateProjectionMatrix()
   this.cam.position.set(x,y,z).setLength(height*.5/Math.tan(13*Math.PI/180)*Math.max(1,.68/this.cam.aspect)).add(this.orbit.target)
   this.orbit.update();this.dirty=true
 }
 render(frame,rest){
   this.lastFrame=frame
   const rig=this.pose(frame,rest)
   this.effects(this.fibreTime??frame/this.meta.fps,this.liquidTime??frame/this.meta.fps,this.strength??1)
   if(!this.orbit.enabled)rig.lens(frame,this.cam)
   this.gl.info.reset()
   this.gl.setRenderTarget(this.target)
   this.gl.setClearColor(0,0)
   this.gl.render(this.scene,this.cam)
   this.gl.setRenderTarget(null)
   this.gl.render(this.pass,this.flat)
   this.dirty=false
 }
}
