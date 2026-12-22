"""Cross-digit surface intersection audit for the nine production poses. Excludes palm and same-digit bearings."""
from pathlib import Path
import itertools,json,bpy
from mathutils.bvhtree import BVHTree
import numpy as np
D=Path(__file__).resolve().parent
sc=bpy.context.scene
rig=bpy.data.objects['BL01_RIG']
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
rig.animation_data_create()
a=bpy.data.actions['BL01_Range']
rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
hands=[o for o in sc.objects if o.name.startswith('Hand.')]
assert len(hands)==2
result={}
for hand in hands:
    names=['thumb','index','middle','ring','little']
    ids=np.empty(len(hand.data.vertices),'i')
    hand.data.attributes['Hinge'].data.foreach_get('value',ids)
    keys=np.array(['hand','index','middle','ring','little','thumb'])[(ids+2)//3]
    poly=np.empty(4*len(hand.data.polygons),'i')
    hand.data.loops.foreach_get('vertex_index',poly)
    poly=poly.reshape(-1,4)
    selected={}
    for name in names:
        rows=poly[keys[poly[:,0]]==name]
        ids,k=np.unique(rows,return_inverse=True)
        selected[name]=ids,k.reshape(-1,4).tolist()
    stats={}
    for frame in (1,13,25,37,49,61,73,85,96):
        sc.frame_set(frame)
        me=hand.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        verts=np.empty(3*len(me.vertices),'f')
        me.vertices.foreach_get('co',verts);verts=verts.reshape(-1,3)
        bvh={k:BVHTree.FromPolygons(verts[ids].tolist(),triangles) for k,(ids,triangles) in selected.items()}
        counts={i+'-'+j:len(bvh[i].overlap(bvh[j])) for i,j in itertools.combinations(names,2)}
        stats[frame]={k:c for k,c in counts.items() if c>0}
    print(hand.name,stats,flush=True)
    result[hand.name]=stats
(D/'checks/digit_clearance.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
assert not any(pair for hand in result.values() for pair in hand.values()),'cross-finger contact in sampled pose'
