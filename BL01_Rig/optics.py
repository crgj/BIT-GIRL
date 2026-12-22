import bpy
def optix(scene):
    settings=bpy.context.preferences.addons['cycles'].preferences
    settings.compute_device_type='OPTIX';settings.refresh_devices()
    selected=[]
    for dev in settings.devices:
        dev.use=dev.type=='OPTIX'
        if dev.use:selected.append(dev.name)
    if not selected:raise RuntimeError('OptiX device missing')
    print('Cycles OptiX',selected,flush=True)
    scene.cycles.device='GPU'
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.cycles.use_denoising=True
