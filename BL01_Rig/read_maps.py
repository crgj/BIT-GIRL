import bpy, pathlib,sys,numpy as np,json
D=pathlib.Path(__file__).resolve().parent
for i in range(2):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name=json.loads((D/f'cache/in{i}.json').read_text('utf8'))['name']
    bpy.ops.wm.fbx_import(filepath=str(pathlib.Path.home()/'Downloads'/name))
    m=list(bpy.context.scene.objects)[0].data
    uv=np.empty((len(m.loops),2),'f');m.uv_layers.active.data.foreach_get('uv',uv.ravel())
    np.save(D/f'cache/uv{i}.npy',uv)
    for im in bpy.data.images:
        file=D/'cache'/(f'map{i}_'+im.name)
        print(file,im.colorspace_settings.name,flush=True)
        file.write_bytes(im.packed_file.data)
