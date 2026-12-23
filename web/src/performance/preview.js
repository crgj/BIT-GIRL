// A moving material inspection window. Keep it in CSS pixels across LOD
// switches and map it to the multisampled target only when it needs redrawing.
export function materialPreview(stage){
 const canvas=stage.gl.domElement
 const spot=stage.u.spot.value
 const reduced=matchMedia('(prefers-reduced-motion: reduce)')
 let pointer=null, progress=0, last=0, x=0, y=0
 const leave=()=>{pointer=null}
 const clear=()=>{
    leave()
    progress=spot.w=0
    stage.dirty=true
 }
 canvas.addEventListener('pointermove',event=>{
    if(!stage.white||event.buttons||event.pointerType==='touch'||!event.isPrimary)return leave()
    pointer={x:event.clientX,y:event.clientY}
 })
 for(const type of ['pointerdown','pointerleave','pointercancel','wheel'])
   canvas.addEventListener(type,leave,{passive:true})
 window.addEventListener('blur',leave)
 document.addEventListener('visibilitychange',leave)
 new ResizeObserver(clear).observe(stage.container)
 function update(now){
    const dt=Math.max(0,Math.min(.08,(now-last)*.001))
    last=now
    if(!pointer&&!progress)return
    const rect=canvas.getBoundingClientRect()
    if(!rect.width||!rect.height)return clear()
    let moved=false
    if(pointer){
       const dx=pointer.x-rect.left-x,dy=rect.bottom-pointer.y-y
       const snap=!progress||reduced.matches||Math.hypot(dx,dy)<.3
       const blend=snap?1:1-Math.exp(-dt*34)
       x+=dx*blend;y+=dy*blend
       moved=!!(dx||dy)
    }
    const goal=pointer?1:0
    if(!moved&&progress===goal&&!stage.dirty)return
    progress=reduced.matches?goal:Math.max(0,Math.min(1,progress+dt*(pointer?2.7:-3.1)))
    const scale=stage.target.width/rect.width
    const max=Math.min(210,.26*Math.min(rect.width,rect.height))
    const size=max*(.14+.86*(1-(1-progress)**3))
    spot.set(x*scale,y*stage.target.height/rect.height,size*scale,progress)
    stage.dirty=true
 }
 return {update,clear}
}
