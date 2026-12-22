"""Run on BL01_多视角动作.blend. Preview frame numbers after -- or leave empty for the final sequence."""
import bpy, sys, time
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from optics import optix
from progress import update
sc=bpy.context.scene
optix(sc)
sc.cycles.denoiser='OPTIX'
sc.render.use_persistent_data=True
args=sys.argv[sys.argv.index('--')+1:]
preview=bool(args)
dest=D/('checks/film' if preview else 'cache/film')
dest.mkdir(parents=True,exist_ok=True)
if preview:
    sc.render.resolution_percentage=40;sc.cycles.samples=5
frames=list(map(int,args)) if preview else range(sc.frame_start,sc.frame_end+1)
cue_frames={m.frame for m in sc.timeline_markers if m.camera}
start=time.perf_counter()
for i in frames:
    dst=dest/f'{i:04d}.png'
    sc.frame_set(i)
    sc.render.filepath=str(dst)
    if not preview and dst.exists() and dst.stat().st_mtime>(D/'BL01_多视角动作.blend').stat().st_mtime and dst.read_bytes()[-8:-4]==b'IEND':
        continue
    bpy.ops.render.render(write_still=True)
    if not preview and (i==1 or i%6==0 or i in cue_frames):
        update(3,f'镜头 {sc.camera.name}　已渲染 {i} / {len(frames)} 帧',dst.relative_to(D).as_posix())
    print('FRAME',i,sc.camera.name,round(time.perf_counter()-start,2),flush=True)
