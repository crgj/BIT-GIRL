import {DataTexture,FloatType,RGBAFormat} from 'three'

// Two clamped bending modes per fibre, shared by both levels of detail.
// Only 4 floats per strand change per tick. Vertices remain on the GPU.
export class FibreMotion{
 constructor(profile){
    this.profile=profile
    this.values=new Float32Array(128*4*Math.ceil(profile.length/512))
    this.texture=new DataTexture(this.values,128,this.values.length/512,RGBAFormat,FloatType)
    this.texture.needsUpdate=true
    this.previous=new Float32Array(48*4)
    this.energy=new Float32Array(48)
 }
 advance(rig,time,strength){
   const dt=time-this.last
   if(!(dt>0&&dt<.24)){
      if(dt!==0)this.energy.fill(0)
   }else{
      const q=rig.real,r=this.previous
      for(let j=0;j<48;j++){
        const i=j*4
        const dot=q[i]*r[i]+q[i+1]*r[i+1]+q[i+2]*r[i+2]+q[i+3]*r[i+3]
        const speed=2*Math.acos(Math.min(1,Math.abs(dot)))/dt
        this.energy[j]=Math.min(1,this.energy[j]*Math.exp(-dt*5)+Math.min(6,speed)*dt*1.8)
      }
   }
   this.previous.set(rig.real)
   this.last=time
   const v=this.values,p=this.profile
   for(let i=0;i<p.length;i+=4){
     const a=p[i]*strength,phase=p[i+1],fine=p[i+2],kick=this.energy[p[i+3]]
     const wave=time*4.19+phase
     v[i]=a*(.91*Math.sin(wave)+.2*Math.cos(2.6*time-phase)+.12*Math.sin(8.1*time+fine)+kick*.63*Math.sin(13*time+phase))
     v[i+1]=a*(.44*Math.cos(wave-.6)+.12*Math.cos(7*time+fine))
     v[i+2]=a*(.31*Math.cos(6.8*time+phase)+.13*Math.sin(10.3*time+fine)+kick*.49*Math.sin(11*time+fine))
     v[i+3]=a*.18*Math.sin(5.5*time+fine)
   }
   this.texture.needsUpdate=true
 }
 // Same envelope as skinVertex for static GLB export.
 displace(v,attr,i){
   const row=attr.array[i*4]*4,t=attr.getY(i),d=this.values
   const b=16*t*t*(1-t)*(1-t),k=2*t-1
   const lateral=b*(d[row]+k*d[row+2])
   v.x+=lateral*(2*attr.getZ(i)-1)
   v.z+=lateral*(2*attr.getW(i)-1)
   v.y+=b*(d[row+1]+k*d[row+3])
   return v
 }
}
