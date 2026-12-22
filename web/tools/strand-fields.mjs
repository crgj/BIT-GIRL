// Reconstruct ring centres in the author's bind space, before meshoptimizer reorders vertices.
// Source topology: BL01_Rig/build.py hose() and strands().
const unit=x=>Math.max(0,Math.min(65535,Math.round(65535*x)))
function centres(p,first,n,sides){
 const rows=[]
 let length=0
 for(let r=0;r<n;r++){
   const start=3*(first+r*sides)
   let x=0,y=0,z=0
   for(let c=0;c<sides;c++){const i=start+c*3;x+=p[i];y+=p[i+1];z+=p[i+2]}
   x/=sides;y/=sides;z/=sides
   if(r){const a=rows[r-1];length+=Math.hypot(x-a.x,y-a.y,z-a.z)}
   rows.push({x,y,z,length,radius:Math.hypot(p[start]-x,p[start+1]-y,p[start+2]-z)})
 }
 return rows
}
export function motionFields(name,p,bones,remap,n){
 const fibre=name.endsWith('透光单丝')
 if(!fibre&&!/(管壁|蓝芯)$/.test(name))return {}
 const dynamic=new Uint16Array(n*4)
 function store(i,a,b,c,d){
   const k=remap[i]*4
   if(k>=dynamic.length)return
   dynamic[k]=a;dynamic[k+1]=unit(b);dynamic[k+2]=unit(c);dynamic[k+3]=unit(d)
 }
 if(!fibre){
    const rows=centres(p,0,p.length/96,32)
    const length=rows.at(-1).length
    const distal=/_(fore|upper|waist|rear_neck|nape|back)_/.test(name)
    // Distance from pump. The two arm sections share a phase at the elbow.
    const start=/B_fore_/.test(name)?.191:/B_dorsal_arm/.test(name)?.23:
      /H_temple/.test(name)?.22:/H_bridge/.test(name)?.088:0
    const phase=name.includes('_R ' )?.17:0
    if(length+start>=1)throw Error('Vessel exceeds the path domain: '+name)
    rows.forEach((row,r)=>{
      const s=start+(distal?length-row.length:row.length)
      for(let j=0;j<32;j++){
        const a=j*Math.PI/16
        store(r*32+j,unit(s),.5+.5*Math.cos(a),.5+.5*Math.sin(a),phase)
      }
    })
    return {dynamic}
 }
 const count=p.length/900
 if(!Number.isInteger(count))throw Error('Invalid 60 by 5 strand topology')
 const profile=new Float32Array(4*count)
 for(let id=0;id<count;id++){
   const first=id*300,rows=centres(p,first,60,5),mid=rows[30]
   const radius=rows.slice(8,-8).reduce((v,c)=>v+c.radius,0)/44
   const length=rows.at(-1).length
   const phase=mid.x*17+mid.y*26+mid.z*21
   const amp=Math.min(.0039, .00195*(length/.16)**.68*(.00021/radius)**.47)
   if(!Number.isFinite(amp)||amp<=0)throw Error('Invalid filament radius')
   profile.set([amp,phase,Math.PI*2*((id*.61803398875)%1),bones[(first+150)*4]],id*4)
   rows.forEach((row,r)=>{
     // First and last three rings reside inside the socket. Use the local XZ normal
     // so all five vertices of a cross section translate by exactly the same amount.
     const a=rows[Math.max(0,r-2)],b=rows[Math.min(59,r+2)]
     const dx=b.x-a.x,dz=b.z-a.z,inv=.5/Math.max(1e-9,Math.hypot(dx,dz))
     for(let j=0;j<5;j++)store(first+r*5+j,id,(r-2)/55,.5-dz*inv,.5+dx*inv)
   })
 }
 return {dynamic,profile}
}
