"""Quantify overlap locations and the spatial extent of their underlying triangles."""
import numpy as np, bpy, sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
rig=bpy.data.objects['BL01_RIG']
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
sc=bpy.context.scene
rig.animation_data_create()
a=bpy.data.actions['BL01_Range']
rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
ob=bpy.data.objects['Frame | 透光内衬']
f=np.empty(len(ob.data.loops),'i')
ob.data.loops.foreach_get('vertex_index',f)
f=f.reshape(-1,3)
rest=np.empty(len(ob.data.vertices)*3,'f')
ob.data.vertices.foreach_get('co',rest)
rest=rest.reshape(-1,3)*1000
for fr in map(int,sys.argv[sys.argv.index('--')+1:]):
 sc.frame_set(fr)
 v=np.empty_like(rest)
 ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',v.ravel())
 v*=1000
 tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 pairs=np.asarray(tree.overlap(tree),dtype=np.int32).reshape(-1,2)
 a,b=pairs[pairs[:,0]<pairs[:,1]].T
 good=~(f[a,:,None]==f[b,None,:]).any(axis=(1,2))
 a,b=a[good],b[good]
 print(fr,len(a),flush=True)
 if len(a):
    p=rest[f[a]].mean(1)
    q=rest[f[b]].mean(1)
    print('range xyz',np.percentile(p,[0,10,50,90,100],axis=0).round(1))
    print('distance',np.percentile(np.linalg.norm(p-q,axis=1),[0,10,50,90,100]).round(2),flush=True)
    print('z20',np.unique(np.floor(p[:,2]/20)*20,return_counts=True),flush=True)
 del tree
