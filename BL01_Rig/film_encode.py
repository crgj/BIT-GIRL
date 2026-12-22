"""Package the five original camera cuts into one chaptered 24 fps AVC movie."""
from pathlib import Path
import subprocess as sp
import json
from film_verify import D,target,verify
from progress import update

sources=D/'cache'/'film'
stamp=(D/'BL01_多视角动作.blend').stat().st_mtime
for i in range(1,289):
    item=sources/f'{i:04d}.png'
    assert item.stat().st_mtime>=stamp,('outdated frame',i)
    with item.open('rb') as f:
        hdr=f.read(24)
        assert int.from_bytes(hdr[16:20],'big')==1080 and int.from_bytes(hdr[20:24],'big')==1350
        f.seek(-8,2)
        assert f.read(4)==b'IEND'
cover='renders/正面.png|renders/侧面.png|renders/背面.png'
update(4,'288 帧已渲染完成。正在编码五个镜头并检查播放。',cover)
cuts=json.loads((D/'checks/film_cameras.json').read_text(encoding='utf8'))['cuts']
marks=[fr-1 for fr,name in cuts]
assert len(marks)==5 and marks[0]==0
tags=[';FFMETADATA1','title=白翎 BL-01 · 多视角动作']
for (_,name),begin,end in zip(cuts,marks,marks[1:]+[288]):
    tags.extend(['[CHAPTER]','TIMEBASE=1/24',f'START={begin}',f'END={end}','title='+name])
metadata=D/'checks/film_chapters.txt'
metadata.write_text(chr(10).join(tags)+chr(10),encoding='utf8')
pending=target.with_suffix('.pending.mp4')
sp.run(['ffmpeg','-hide_banner','-y','-v','error','-xerror','-framerate','24','-start_number','1',
        '-i',str(sources/'%04d.png'),'-f','ffmetadata','-i',str(metadata),'-map','0:v:0','-map_metadata','1',
        '-map_chapters','1','-frames:v','288','-an','-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-c:v','libx264','-preset','slow','-crf','14','-threads','10','-g','48',
        '-force_key_frames',','.join(f'{t/24:.7f}' for t in marks),'-movflags','+faststart',str(pending)],check=True)
update(5,'视频编码完成。逐帧解码并核对时长、镜头起点及画面变化。',cover)
report=verify(pending)
pending.replace(target)
# A review strip sampled directly from the encoded movie, one frame per cut.
sp.run(['ffmpeg','-v','error','-y','-i',str(target),'-vf',
        "select='eq(n,23)+eq(n,81)+eq(n,133)+eq(n,184)+eq(n,280)',scale=320:400:flags=lanczos,tile=5x1:padding=4:color=0x0c131a",
        '-frames:v','1','-update','1',str(target.with_suffix('.png'))],check=True)
(D/'checks/film_verify.json').write_text(json.dumps(report,indent=2),encoding='utf8')
movie=dict(url=target.relative_to(D).as_posix(),
           shots=[[(first-1)/24,name.split('/')[-1].strip()] for first,name in cuts])
update(6,'多视角动作片已完成　12 秒 · 24 fps · 1080 × 1350',cover,movie=movie)
