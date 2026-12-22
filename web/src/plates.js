// Nominal film framing for fixed-resolution comparisons. All measurements use
// the underlying WebGL drawing buffer rather than the composited page.
export const shots={
 38:[[-1210,1945,3450],[-22,1606,-7],17.16,17,1],
 39:[[-379,2090,834],[-17,1959,-9],20.67,21,2.5],
 40:[[-2529,1496,-3099],[42.1,1566,-35.4],17.028,-62,3],
 41:[[-1330,1635,4119],[-12,1397,-4],25.46,26,5]
}
export function configurePlate(i,cam,controls,s,renderer){
 const [from,to,fov,turn,nod]=shots[i]
 for(const obj of [s,s.goal])Object.assign(obj,{turn,nod,elbow:20,grasp:18})
 if(i===40)for(const obj of [s,s.goal])Object.assign(obj,{retreat:300,probe:490,orbit:100,jaw:25})
 cam.clearViewOffset();cam.aspect=innerWidth/innerHeight
 cam.zoom=1;cam.fov=fov
 cam.position.set(...from);controls.target.set(...to)
 controls.update();cam.updateProjectionMatrix()
 renderer.setPixelRatio(1);renderer.setSize(innerWidth,innerHeight)
 document.body.classList.add('clean','plate')
}
