// Rest-shape field shared by the pelvic cradle, thoracic rails and textile routes.
// The terminal point of the robot arm and all rotating limb frames stay invariant.
export function torsoPoint(x,y,z){
 const u=Math.min(1,Math.max(0,(1775-y)/500)),g=(c,r)=>Math.exp(-(((y-c)/r)**2))
 const waist=g(1497,81),hip=g(1350,83),chest=g(1665,70)
 const drop=44*u*u*(3-2*u)
 const width=1-.103*waist-.044*hip-.052*chest
 return [x*width,y-drop+5*chest+22*g(1776,60),z*(1-.087*waist+chest*.14)+chest*10-10*waist+hip*6]
}
export function fitTorso(...pieces){
 for(const g of pieces)for(const obj of g.children){
   if(!obj.isMesh||obj.userData.moving)continue
   obj.updateMatrix()
   const geo=obj.geometry.clone().applyMatrix4(obj.matrix)
   const p=geo.attributes.position
   for(let j=0;j<p.count;j++)p.setXYZ(j,...torsoPoint(p.getX(j),p.getY(j),p.getZ(j)))
   geo.computeVertexNormals();geo.computeBoundingSphere()
   obj.position.set(0,0,0);obj.quaternion.identity();obj.scale.setScalar(1)
   obj.geometry=geo
 }
}
