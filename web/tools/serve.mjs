import {createServer} from 'node:http'
import {createReadStream} from 'node:fs'
import {stat} from 'node:fs/promises'
import {extname} from 'node:path'
const types={'.mp4':'video/mp4','.webp':'image/webp','.svg':'image/svg+xml','.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json'}
const port=Number(process.env.PORT||4173)
const published=/^\/(?:index\.html|workshop\.html|motion\.html|assets\/(?:crest\.svg|v4\/[a-zA-Z0-9_-]+\.(?:js|json|mp4|webp)))$/
createServer(async(req,res)=>{
 const pathname=req.url.split('?')[0]||'/'
 const path=pathname==='/'?'/index.html':pathname
 const fail=(status,headers={})=>{res.writeHead(status,headers);res.end()}
 if(!published.test(path))return fail(404)
 if(!['GET','HEAD'].includes(req.method))return fail(405,{Allow:'GET, HEAD'})
 const file=new URL('..'+path,import.meta.url)
 const info=await stat(file).catch(()=>null)
 if(!info?.isFile())return fail(404)
 const {size}=info
 const headers={'Content-Type':types[extname(path)],'Cache-Control':'no-cache','Accept-Ranges':'bytes'}
 const range=req.headers.range
 let start=0,end=size-1
 if(range){
   const m=/^bytes=(\d*)-(\d*)$/.exec(range)
   const invalid=()=>fail(416,{'Content-Range':'bytes */'+size})
   if(!m||!(m[1]||m[2]))return invalid()
   start=m[1]?Number(m[1]):Math.max(size-Number(m[2]),0)
   if(m[1]&&m[2])end=Math.min(end,Number(m[2]))
   if(start>end)return invalid()
   headers['Content-Range']='bytes '+start+'-'+end+'/'+size
 }
 headers['Content-Length']=end-start+1
 res.writeHead(range?206:200,headers)
 if(req.method==='HEAD')return res.end()
 const stream=createReadStream(file,{start,end})
 res.on('close',()=>stream.destroy())
 stream.on('error',()=>res.destroy())
 stream.pipe(res)
}).listen(port,'127.0.0.1',function(){console.log('http://127.0.0.1:'+this.address().port)})
