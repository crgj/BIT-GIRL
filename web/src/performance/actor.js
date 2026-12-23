import {FibreMotion} from './dynamics.js'
import * as T from 'three'
import {PosePlayer} from './rig.js'
import {skinVertex,surface} from './shading.js'
import {readAsset,readTake,decodeModel} from './assets.js'
const parts=name=>{
 if(/Head|颞侧/.test(name))return 'head'
 if(/Hand/.test(name))return 'hands'
 if(/胸腹|Ferrules/.test(name))return 'fibres'
 if(/^[HB]_|蓝管/.test(name))return 'circuit'
 if(/Frame/.test(name))return 'liner'
 return 'body'
}
async function texture(bytes){
 const url=URL.createObjectURL(new Blob([bytes],{type:'image/png'}))
 try{
    const tex=await new T.TextureLoader().loadAsync(url)
    tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.anisotropy=6
    return tex
 }finally{URL.revokeObjectURL(url)}
}

export class Actor{
 constructor(meta,scene,workshop=false){
   this.meta=meta;this.scene=scene;this.workshop=workshop
   this.state='motion';this.levels={};this.hidden=new Set();this.materials=new Map()
 }
 async open(){
   const first=this.level('motion')
   const take=readTake(...await readAsset('take'))
   const rig=this.rig=new PosePlayer(this.meta,take)
   const [normalTex,twill]=await Promise.all(take.images.map(texture))
   take.images=null
   const sizes=this.meta.lights.map(l=>new T.Vector2(...l.size).multiplyScalar(.5))
   const radiance=this.meta.lights.map(l=>new T.Vector3(...l.color).multiplyScalar(l.power))
   const vecs=()=>this.meta.lights.map(()=>new T.Vector3())
   this.u={modes:{value:null},shellShift:{value:new T.Vector3()},workGrade:{value:0},qReal:{value:rig.real},qDual:{value:rig.dual},finish:{value:0},reveal:{value:1},spot:{value:new T.Vector4(0,0,1,0)},flow:{value:0},
    twill:{value:twill},normalTex:{value:normalTex},lampColor:{value:radiance},
    halfSize:{value:sizes},lamp:{value:rig.lightPositions},across:{value:vecs()},upLamp:{value:vecs()}}
   this.attach('motion',await first)
 }
 material(key){
   const id=parseInt(key)
   if(!this.materials.has(id)){
     const clear=[7,8,11,12,13,14,15,16,17,18,21].includes(id)
     const mat=new T.ShaderMaterial({name:key,defines:{...(this.workshop?{WORKSHOP:1}:{}),...(id>=11&&id<=13?{STRAND:1}:{}),...([8,10].includes(id)?{VESSEL:1}:{})},vertexShader:skinVertex,fragmentShader:surface,
       side:T.DoubleSide,transparent:clear,depthWrite:true,uniforms:{...this.u,kind:{value:id}}})
     mat.forceSinglePass=true
     this.materials.set(id,mat)
   }
   return this.materials.get(id)
 }
 async level(name){return decodeModel(...await readAsset(name))}
 attach(name,buffers){
   const group=new T.Group()
   this.levels[name]=group
   buffers.forEach((b,i)=>{
      const geo=new T.BufferGeometry(),meta=this.meta.meshes[i]
      const attr=(key,buf,n=4,normalized=true)=>geo.setAttribute(key,new T.BufferAttribute(buf,n,normalized))
      attr('point',b.xyz)
      attr('nAO',b.normal)
      attr('joints',b.skin,4,false)
      attr('blends',b.weight)
      attr('paint',b.fx)
      if(b.dynamic)attr('dynamics',b.dynamic)
      if(b.profile&&!this.fibres){
        this.fibres=new FibreMotion(b.profile)
        this.u.modes.value=this.fibres.texture
      }
      if(b.uv)attr('uv',b.uv,2)
      geo.setIndex(new T.BufferAttribute(b.index,1))
      const materials=b.groups.map((g,k)=>{
        geo.addGroup(g.start,g.count,k)
        return this.material(meta.materials.find(key=>parseInt(key)===g.id))
      })
      geo.boundingSphere=new T.Sphere(new T.Vector3(0,0,.55),1.26)
      const m=new T.Mesh(geo,materials)
      if(!b.dynamic&&materials.some(mat=>mat.defines.VESSEL))attr('dynamics',new Uint16Array(b.n*4))
      m.name=meta.name;m.frustumCulled=false;m.userData.part=parts(m.name)
      if(m.name.includes('管壁'))m.renderOrder=2
      if(m.name.includes('束箍'))m.renderOrder=3
      group.add(m)
   })
   this.scene.add(group);group.visible=false
   this.setLevel(this.state)
 }
 setLevel(name){
   if(!this.levels[name])return
   this.state=name
   for(const [k,group] of Object.entries(this.levels)){
      group.visible=k===name
      for(const mesh of group.children)mesh.visible=!this.hidden.has(mesh.userData.part)
   }
   this.dirty=true
 }
 get white(){return this.u.finish.value===1}
 finish(index){
   this.u.finish.value=index
   this.u.reveal.value=index===1?0:1
   for(const mat of this.materials.values())mat.wireframe=index===2
   this.dirty=true
 }
 effects(time,flow,strength){
    this.u.flow.value=flow
    this.fibres.advance(this.rig,time,strength)
 }
 pose(frame,rest){
   const rig=this.rig.at(frame,rest)
   rig.rotations.forEach((q,i)=>{
     this.u.across.value[i].set(1,0,0).applyQuaternion(q)
     this.u.upLamp.value[i].set(0,1,0).applyQuaternion(q)
   })

   return rig
 }
}
