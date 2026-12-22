import {chromium} from 'playwright-core'
import {skinVertex} from '../src/performance/shading.js'

// Diagnostic only. Capture the production shader output before camera projection.
export async function checkSkin(batches){
 const browser=await chromium.launch({channel:'msedge',headless:true})
 try{
   const page=await browser.newPage()
   return await page.evaluate(({source,batches})=>{
     const gl=document.createElement('canvas').getContext('webgl2',{powerPreference:'high-performance'})
     if(!gl)throw Error('WebGL 2 unavailable')
     const info=gl.getExtension('WEBGL_debug_renderer_info')
     const gpu=gl.getParameter(info?info.UNMASKED_RENDERER_WEBGL:gl.RENDERER)
     const p=gl.createProgram()
     function shader(type,text){
        const s=gl.createShader(type)
        gl.shaderSource(s,text)
        gl.compileShader(s)
        if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s))
        gl.attachShader(p,s)
     }
     shader(gl.VERTEX_SHADER,`#version 300 es
precision highp float;
#define varying out
#define attribute in
in vec2 uv;
uniform mat4 projectionMatrix,modelViewMatrix;
`+source)
     shader(gl.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;out vec4 color;void main(){color=vec4(1);}')
     gl.transformFeedbackVaryings(p,['pos'],gl.INTERLEAVED_ATTRIBS)
     gl.linkProgram(p)
     if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p))
     gl.useProgram(p)
     const samples=batches[0].samples
     for(const [name,Type,key] of [['point',Uint16Array,'xyz'],['blends',Uint16Array,'weight'],['joints',Uint8Array,'skin']]){
       gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer())
       gl.bufferData(gl.ARRAY_BUFFER,new Type(samples[key]),gl.STATIC_DRAW)
       const i=gl.getAttribLocation(p,name)
       gl.enableVertexAttribArray(i)
       gl.vertexAttribPointer(i,4,Type===Uint16Array?gl.UNSIGNED_SHORT:gl.UNSIGNED_BYTE,name!=='joints',0,0)
     }
     const out=new Float32Array(samples.xyz.length/4*3)
     const dst=gl.createBuffer()
     gl.bindBuffer(gl.TRANSFORM_FEEDBACK_BUFFER,dst)
     gl.bufferData(gl.TRANSFORM_FEEDBACK_BUFFER,out.byteLength,gl.STREAM_READ)
     gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER,0,dst)
     gl.enable(gl.RASTERIZER_DISCARD)
     const frames=batches.map(({frame,real,dual,ref})=>{
        gl.uniform4fv(gl.getUniformLocation(p,'qReal[0]'),real)
        gl.uniform4fv(gl.getUniformLocation(p,'qDual[0]'),dual)
        gl.beginTransformFeedback(gl.POINTS)
        gl.drawArrays(gl.POINTS,0,out.length/3)
        gl.endTransformFeedback()
        gl.getBufferSubData(gl.TRANSFORM_FEEDBACK_BUFFER,0,out)
        if(gl.getError()!==gl.NO_ERROR||ref.length!==out.length)throw Error('Transform feedback failed')
        const errors=[]
        for(let i=0;i<out.length;i+=3)errors.push(1000*Math.hypot(out[i]-ref[i],out[i+1]-ref[i+1],out[i+2]-ref[i+2]))
        errors.sort((a,b)=>a-b)
        return {frame,count:errors.length,median:errors[errors.length>>1],p99:errors[Math.floor(errors.length*.99)],max:errors.at(-1)}
     })
     return {gpu,frames}
   },{source:skinVertex,batches})
 }finally{await browser.close()}
}
