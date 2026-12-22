"""Inspect the delivered rig instead of inferred finger labels. Run on .blend or the reimported FBX."""
import bpy
import numpy as np
from mathutils import Matrix
def inspect(rig):
    report={}
    scene=bpy.context.scene
    if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    if rig.animation_data:rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
    for side,sg in [('L',1),('R',-1)]:
        palm=rig.pose.bones['hand.'+side]
        assert len(palm.children)==5, 'expected five independent finger chains on '+side
        ob=next(o for o in scene.objects if o.name.startswith('Hand.'+side))
        for d in ('thumb','index','middle','ring','little'):
            chain=[rig.pose.bones[f'{d}.{j:02}.{side}'] for j in (1,2,3)]
            assert chain[0].parent==palm and chain[1].parent==chain[0] and chain[2].parent==chain[1]
            for u,v in zip(chain,chain[1:]):assert (u.tail-v.head).length<1.e-5
            assert all(b.length>.012 for b in chain)
            assert all(ob.vertex_groups.get(b.name) is not None for b in chain)
        def pos():
            me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            p=np.empty(len(me.vertices)*3,'f')
            me.vertices.foreach_get('co',p)
            return p.reshape(-1,3)
        a=pos()
        group=np.array([ob.vertex_groups[v.groups[0].group].name for v in ob.data.vertices])
        for d in ('thumb','index','middle','ring','little'):
            for j in (1,2,3):
                b=rig.pose.bones[f'{d}.{j:02}.{side}']
                orig=b.matrix_basis.copy()
                b.matrix_basis=Matrix.Rotation(.28,4,'X')
                bpy.context.view_layer.update()
                delta=np.linalg.norm(pos()-a,axis=1)*1000
                moving=[f'{d}.{k:02}.{side}' for k in range(j,4)]
                for key in moving:
                    assert (group==key).any() and delta[group==key].max()>2, key
                assert delta[~np.isin(group,moving)].max()<.01, b.name
                report[b.name]=round(float(delta[group==b.name].max()),3)
                b.matrix_basis=orig
                bpy.context.view_layer.update()
    return report
if __name__=='__main__':print(inspect(bpy.data.objects['BL01_RIG']))
