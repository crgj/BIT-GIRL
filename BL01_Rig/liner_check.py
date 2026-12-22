"""BVH overlap test on different, non-adjacent triangles. Input is the generated rest mesh."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np,json,sys
D=Path(__file__).resolve().parent
def check(filepath):
    arr=np.load(D/filepath)
    v=arr['inside']; f=arr['inner_faces']
    return overlaps(v,f)
def overlaps(v,f):
    tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    pairs=np.asarray(tree.overlap(tree),dtype=np.int32).reshape(-1,2)
    a,b=pairs[pairs[:,0]<pairs[:,1]].T
    disjoint=~(f[a,:,None]==f[b,None,:]).any(axis=(1,2))
    metrics=dict(triangles=len(f),overlaps=int(disjoint.sum()),vertices=len(v))
    print('Interior',metrics,flush=True)
    return metrics
if __name__=='__main__':
    file=sys.argv[sys.argv.index('--')+1]
    if file=='poses':
        import bpy
        sc=bpy.context.scene
        rig=bpy.data.objects['BL01_RIG']
        if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
        rig.animation_data_create()
        act=bpy.data.actions['BL01_Range']
        rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
        liner=bpy.data.objects['Frame | 透光内衬']
        topo=np.empty(len(liner.data.loops),'i')
        liner.data.loops.foreach_get('vertex_index',topo)
        topo=topo.reshape(-1,3)
        points=np.empty(len(liner.data.vertices)*3,'f')
        report={}
        for fr in (1,25,49,73,13,37,61,85,96):
            sc.frame_set(fr)
            liner.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',points)
            print('Pose',fr,flush=True)
            report[fr]=overlaps(points.reshape(-1,3)*1000,topo)
            (D/'checks/liner_poses.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        assert all(m['overlaps']==0 for m in report.values())
    else:
        metrics=check(file)
        (D/file).with_suffix('.qa.json').write_text(json.dumps(metrics),encoding='utf8')
        assert metrics['overlaps']==0
