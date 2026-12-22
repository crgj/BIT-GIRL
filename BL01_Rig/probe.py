import bpy, pathlib,sys,numpy as np, json
D=pathlib.Path(__file__).resolve().parent
sources=['20261222180008_b03a46b7.fbx','20261222165327_efbcb5b2 (1).fbx']
for i,file in enumerate(sources):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    print('Loading',file,flush=True)
    bpy.ops.wm.fbx_import(filepath=str(pathlib.Path.home()/'Downloads'/file))
    bpy.context.view_layer.update()
    meta=[]
    for k,o in enumerate(bpy.context.scene.objects):
        e=dict(name=o.name,type=o.type,pos=list(o.location),rot=list(o.rotation_euler),scale=list(o.scale),dim=list(o.dimensions))
        if o.type=='MESH':
            m=o.data;nv=len(m.vertices); nf=len(m.polygons)
            v=np.empty(nv*3,'f');m.vertices.foreach_get('co',v);mat=np.array(o.matrix_world)
            v=(v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]).astype('f')
            e.update(v=nv,f=nf,corners=len(m.loops),bounds=[v.min(0).tolist(),v.max(0).tolist()],mats=[a.name if a else None for a in m.materials],uv=[l.name for l in m.uv_layers],colors=[l.name for l in m.color_attributes],groups=len(o.vertex_groups))
            if nv>5000:
                m.calc_loop_triangles()
                f=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',f)
                np.savez(D/'cache'/f'src{i}_{k}.npz',v=v,f=f.reshape(-1,3))
        meta.append(e)
    info=dict(name=file,objects=meta,images=[(p.name,list(p.size),p.packed_file is not None) for p in bpy.data.images])
    (D/'cache'/f'in{i}.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
    print('loaded',len(meta),str(meta[:2])[:1250],info['images'][:5],flush=True)
