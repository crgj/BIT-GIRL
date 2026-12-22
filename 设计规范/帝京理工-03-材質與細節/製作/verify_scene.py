"""Open a saved .blend in background, check actual file paths and shader wiring."""
from pathlib import Path
import bpy
base=Path(bpy.data.filepath).resolve().parent
assert base.name and len(bpy.data.scenes)==2
def check():
    images=[im for im in bpy.data.images if im.source=='FILE']
    for im in images:
        p=Path(bpy.path.abspath(im.filepath)).resolve()
        assert im.filepath.startswith('//') and base in p.parents and p.is_file(),im.filepath
    for i in range(1,7):
        m=next(m for m in bpy.data.materials if m.name.startswith(f'M{i:02} '))
        node=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        fields=['Base Color','Roughness','Normal']+(['Alpha'] if i==3 else [])
        assert all(node.inputs[key].is_linked for key in fields),m.name
        assert m.use_fake_user and m.users>1,m.name
        images4=[n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
        for field in fields:
            src=node.inputs[field].links[0].from_node
            if field=='Normal':
                assert src.type=='NORMAL_MAP'
                src=src.inputs['Color'].links[0].from_node
            assert src.type=='TEX_IMAGE'
            expected={'Base Color':'Color','Roughness':'Roughness','Normal':'NormalGL','Alpha':'Opacity'}[field]
            assert Path(bpy.path.abspath(src.image.filepath)).stem==expected
        assert any(n.label.startswith('Optional displacement') and not n.outputs['Color'].is_linked
                   for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
        assert len(images4)==(5 if i==3 else 4)
        for im in images4:
            assert im.colorspace_settings.name==('sRGB' if im.filepath.endswith('/Color.png') or im.filepath.endswith('\\Color.png') else 'Non-Color')
    for sc in bpy.data.scenes:
        assert sc.camera and any('DIT crest' in ob.name for ob in sc.objects)
    print('Verified 2 scenes, 6 materials with optional height and',len(images),'relative images')
check()
