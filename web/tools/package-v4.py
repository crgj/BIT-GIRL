"""Publish the runtime, source and independent witness samples. Use only local inputs."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import shutil
root=Path(__file__).resolve().parents[1]
archive=root/'BL-01_ThreeJS_V4.zip'
cache=root.parent/'BL01_Rig/cache/v4-web'
samples=root/'checks/v4/samples'
if (cache/'witness.json').exists():
    samples.mkdir(exist_ok=True,parents=True)
    for name in ['witness.json']+[f'{i}.map' for i in range(86)]:
        shutil.copyfile(cache/name,samples/name)
entries=['index.html','workshop.html','package.json','package-lock.json','README.md','motion.html']
for name in ['desktop.png','palm.png','compare.png','inspect.png','phone.png','edit.png','workshop/shot2.png','workshop/main.png','workshop/detail.png','webgl.json','geometry.json','review.md','player.json','paths.json','live/studio.png','live/BL01_dynamics.mp4','live/tracks.json']:
    entries.append('checks/v4/'+name)
for directory in ('src','tools','assets','references','tests','checks/v4/samples'):
    for file in (root/directory).rglob('*'):
        if file.is_file() and '__pycache__' not in file.parts and file.name!='package.py':
            entries.append(file.relative_to(root).as_posix())
assert len(list(samples.glob('*.map')))==86
with ZipFile(archive,'w',compression=ZIP_DEFLATED,compresslevel=4) as z:
    for name in sorted(entries):
        z.write(root/name,'web/'+name)
with ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(set(entries))
    for name in ['detail.js','take.js','motion.js','BL01.mp4']:
        assert z.getinfo('web/assets/v4/'+name).file_size>1000000
    print(archive,len(entries),'files',archive.stat().st_size,'bytes')
