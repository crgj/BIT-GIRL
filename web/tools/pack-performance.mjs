import {motionFields} from './strand-fields.mjs'
import fs from 'node:fs'
import path from 'node:path'
import {gzipSync} from 'node:zlib'
import sharp from 'sharp'
import {MeshoptEncoder as E,MeshoptSimplifier as S} from 'meshoptimizer'
import assert from 'node:assert/strict'
const cache='../BL01_Rig/cache/v4-web', dest='assets/v4'
const scene=JSON.parse(fs.readFileSync(dest+'/scene.json'))
function load(file,Type=Uint8Array){
 const data=fs.readFileSync(path.join(cache,file))
 return new Type(data.buffer,data.byteOffset,data.byteLength/Type.BYTES_PER_ELEMENT)
}
function savePayload(tag,meta,pieces){
 const bytes=Buffer.concat(pieces)
 const compressed=gzipSync(bytes,{level:5})
 const b64=compressed.toString('base64').match(/.{1,262144}/g)
 fs.writeFileSync(dest+'/'+tag+'.js','window.BL01Asset('+JSON.stringify(tag)+','+JSON.stringify(meta)+','+JSON.stringify(b64)+')')
 console.log(tag,bytes.length,compressed.length)
}
await Promise.all([E.ready,S.ready])
const toByte=x=>Math.min(255,Math.max(0,Math.round(x*255)))
const normalize=x=>Math.min(65535,Math.max(0,Math.round(x*65535)))
function prepare(i,m,preview){
 const pull=(ext,type=Float32Array)=>load(i+'.'+ext,type)
 const p=pull('pos'), norm=pull('norm'), j=pull('bones',Uint8Array), w=pull('weights')
 const fields=pull('fields'),ao=pull('ao',Uint8Array),f=pull('tri',Uint32Array),labels=pull('mat',Uint32Array)
 const codes=m.materials.map(mat=>parseInt(mat))
 const face=m.name.startsWith('Head'),filament=m.name.startsWith('胸腹')
 const extra=[], uv=face?pull('uv'):null
 if(face){
   const corners=pull('corners'),table=new Map()
   for(let k=0;k<f.length;k++){
     if(codes[labels[Math.floor(k/3)]]!==1)continue
     const id=f[k],u=normalize(corners[2*k]),v=normalize(corners[2*k+1])
     if(u===normalize(uv[id*2])&&v===normalize(uv[id*2+1]))continue
     const key=id*4294967296+u*65536+v
     if(!table.has(key)){table.set(key,m.vertices+extra.length);extra.push([id,u,v])}
     f[k]=table.get(key)
   }
 }
 const positions=extra.length?new Float32Array(p.length+extra.length*3):p
 if(extra.length){
   positions.set(p)
   for(let t=0;t<extra.length;t++){let v=extra[t][0];positions.set(p.subarray(v*3,v*3+3),p.length+t*3)}
 }
 const counts=codes.map(()=>0)
 for(const a of labels)counts[a]+=3
 const per=counts.map(count=>new Uint32Array(count)), cursor=counts.map(()=>0)
 for(let t=0;t<labels.length;t++){
   const key=labels[t],d=per[key],start=cursor[key]
   d[start]=f[t*3];d[start+1]=f[t*3+1];d[start+2]=f[t*3+2]
   cursor[key]+=3
 }
 // Keep UV boundaries and compression rings. Resample the 60-point centreline only for playback.
 if(preview&&filament){
    const keys=Array.from({length:60},(_,k)=>k).filter(k=>k<3||k>56||k%4===0)
    const out=codes.map(()=>[])
    for(let root=0;root<m.vertices/300;root++){
      const arr=out[labels[root*590]]
      for(let h=1;h<keys.length;h++){
        const a=root*300+5*keys[h-1],b=root*300+5*keys[h]
        for(const [idx,next] of [[0,2],[2,4],[4,0]])arr.push(a+idx,a+next,b+next,a+idx,b+next,b+idx)
      }
    }
    for(let k=0;k<per.length;k++)per[k]=new Uint32Array(out[k])
 }else if(preview&&m.triangles>1500){
   const ratio=face?.14:m.name.startsWith('Frame')?.052:m.name.startsWith('Body')?.173:m.triangles>50000?.32:.45
   for(let k=0;k<per.length;k++){
     if(per[k].length<2700)continue
     const target=Math.floor(per[k].length*ratio/3)*3
     const [idx]=S.simplify(per[k],positions,3,target,.006,['Sparse'])
     if(idx.length>=3)per[k]=idx
   }
 }
 const size=per.reduce((n,a)=>n+a.length,0),index=new Uint32Array(size)
 let off=0
 const groups=[]
 for(let k=0;k<per.length;k++){
   if(!per[k].length)continue
   groups.push({id:codes[k],start:off,count:per[k].length})
   index.set(per[k],off);off+=per[k].length
 }
 const [remap,n]=S.compactMesh(index)
 const xyz=new Uint16Array(n*4),nj=new Uint8Array(n*4),skin=new Uint8Array(n*4),weights=new Uint16Array(n*4),fx=new Uint8Array(n*4)
 const tex=face?new Uint16Array(n*2):null
 const links=[]
 for(let k=0;k<remap.length;k++){
   let dest=remap[k]
   if(dest>=n)continue
   const ext=extra[k-m.vertices],src=ext?ext[0]:k
   const a=src*3,b=src*4,r=dest*4
   for(let l=0;l<3;l++){
     xyz[r+l]=normalize((p[a+l]-(l===2?.56:0))/1.28+.5)
     nj[r+l]=toByte(.5+.5*norm[a+l])
     fx[r+l]=toByte(fields[a+l])
   }
   xyz[r+3]=normalize(fields[a]/1024)
   fx[r+3]=ao[src]
   for(let l=0;l<4;l++){skin[r+l]=j[b+l];weights[r+l]=normalize(w[b+l])}
   if(face){
      tex[dest*2]=ext?ext[1]:normalize(uv[src*2])
      tex[dest*2+1]=ext?ext[2]:normalize(uv[src*2+1])
   }
   if(!preview && k<m.vertices && k%Math.max(1,Math.floor(m.vertices/37))===0)links.push([k,dest])
 }
 const {dynamic,profile}=motionFields(m.name,p,j,remap,n)
 const buffers=[xyz,nj,skin,weights,fx]
 if(tex)buffers.push(tex)
 if(dynamic)buffers.push(dynamic)
 const streams=buffers.map(a=>E.encodeVertexBuffer(new Uint8Array(a.buffer),n,a.byteLength/n))
 if(profile)streams.push(new Uint8Array(profile.buffer))
 streams.push(E.encodeIndexBuffer(new Uint8Array(index.buffer),index.length,4))
 if(!preview)fs.writeFileSync(cache+'/'+i+'.map',JSON.stringify(links))
 return {info:{n,groups,indices:size,uv:face,dynamic:!!dynamic,profile:!!profile,sizes:streams.map(b=>b.length)},streams}
}
for(const key of ['motion','detail']){
 let pieces=[],meshes=[]
 for(let i=0;i<scene.meshes.length;i++){
    const {info,streams}=prepare(i,scene.meshes[i],key==='motion')
    meshes.push(info);pieces.push(...streams)
    if(info.n>40000)console.log(scene.meshes[i].name,info.n,info.indices/3)
 }
 const info={meshes,faces:meshes.reduce((n,m)=>n+m.indices/3,0)}
 if(key==='detail')assert.equal(info.faces,scene.meshes.reduce((n,m)=>n+m.triangles,0))
 savePayload(key,info,pieces)
}
const tracks=['poses','lenses','lights'].map(f=>load(f))
const images=await Promise.all(['normal','carbon'].map(file=>sharp(load(file)).png().toBuffer()))
savePayload('take',{tracks:tracks.map(b=>b.length),images:images.map(b=>b.length)},[...tracks,...images])
fs.copyFileSync('node_modules/meshoptimizer/LICENSE.md',dest+'/meshoptimizer-LICENSE.txt')
fs.copyFileSync('../BL01_Rig/renders/BL01_多视角动作.mp4',dest+'/BL01.mp4')
