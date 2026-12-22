"""Read the selected Blender scene and sample camera cuts and physical bone excursions."""
import bpy, numpy as np, json
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view as project
sc=bpy.context.scene
cast=bpy.data.objects['BL01_RIG']
cues=sorted((m.frame,m.camera.name) for m in sc.timeline_markers if m.camera)
assert len(set(n for f,n in cues))==5, ('expected five cut cameras',cues)
assert (sc.frame_start,sc.frame_end,sc.render.fps)==(1,288,24)
report={'cuts':cues,'shots':[]}
for index,(start,cam) in enumerate(cues):
    stop=cues[index+1][0]-1 if index<len(cues)-1 else sc.frame_end
    sample=[]
    for fr in [start,round((3*start+stop)/4),(start+stop)//2,round((start+3*stop)/4),stop]:
        sc.frame_set(fr)
        assert sc.camera.name==cam,(fr,sc.camera.name,cam)
        pb=cast.pose.bones
        sample.append([list(pb[key].tail) for key in ('head','hand.L','hand.R','index.03.R','middle.03.R')])
        if index in (1,2,3,4):
            names=['hand.R','index.03.R','middle.03.R','thumb.03.R','little.03.R']
            if index!=2:names+=['hand.L','middle.03.L','head']
            for n in names:
                for pt in (pb[n].head,pb[n].tail):
                    u,v,z=project(sc,sc.camera,cast.matrix_world@pt)
                    assert z>0 and .037<u<.963 and .037<v<.963,(cam,fr,n,u,v)
    motion=float(np.linalg.norm(np.ptp(sample,axis=0),axis=1).max())
    assert motion>.025,(cam,motion)
    report['shots'].append(dict(camera=cam,range_mm=round(1000*motion,1)))
print(report,flush=True)
(Path(__file__).resolve().parent/'checks/film_cameras.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
