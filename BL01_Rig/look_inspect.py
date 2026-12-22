import bpy
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.refresh_devices();print([(d.name,d.type) for d in prefs.devices])
for m in bpy.data.materials:
 print(m.name)
 if m.name[:2] in ['01','03','07','09','10','12']:
    for n in m.node_tree.nodes:
        if n.type in ('BSDF_PRINCIPLED','TEX_IMAGE','EMISSION','BUMP','MIX_SHADER','MAPPING'):
            print(n.type,n.name,[(k.name,k.links[0].from_node.name if k.is_linked else (round(k.default_value,6) if k.type=='VALUE' else [round(v,4) for v in k.default_value])) for k in n.inputs if k.enabled and k.type in ('VALUE','RGBA','VECTOR') and (k.is_linked or k.name in ('Scale','Base Color','Roughness','Strength','Distance','Transmission Weight','Coat Weight','Coat Roughness','Emission Strength','Specular IOR Level','Subsurface Weight','IOR'))])
print('FBX',[(o.name,len(o.data.vertices)) for o in bpy.context.scene.objects if o.type=='MESH'][:16])
