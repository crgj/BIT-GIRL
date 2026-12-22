"""Read and check the delivered files. Run after both renders and the FBX round trip."""
from pathlib import Path
from PIL import Image
import json,subprocess,math
D=Path(__file__).resolve().parent
R=D/'renders'
C=D/'checks'
def load(name):
    return json.loads((C/(name+'.json')).read_text('utf8'))
def inspect(path,width,height,depth=16):
    with path.open('rb') as fh:
        header=fh.read(26)
    assert header[:8]==b'\x89PNG\r\n\x1a\n' and header[24]==depth,(path,header[24])
    with Image.open(path) as img:
        assert img.size==(width,height),(path,img.size)
        img.verify()
    return [width,height,depth]
def audit():
    latest=(D/'BL01_白翎.blend').stat().st_mtime
    def fresh(p):
        assert p.stat().st_mtime>=latest, str(p)+' is older than the saved scene'
    fresh(D/'BL01_白翎.fbx')
    for n in ('validation','roundtrip','colour','assembly'):
        fresh(C/(n+'.json'))
    v=load('validation')
    f=load('roundtrip')
    a=load('assembly')
    assert a['ends']==6544 and len(a['frames'])==9 and a['sockets']==120
    assert v['bones']==f['bones']==48 and v['meshes']==f['weighted']==86
    assert len(v['finger_rotation_mm'])==len(f['finger_rotation_mm'])==30
    assert len(v['frames'])==9 and v['normal'] in f['embedded_images']
    normal=inspect(D/'textures'/v['normal'],2048,2048)
    stills={}
    for tag in ('正面','侧面','背面','头部','01_面甲','02_肌束','03_颈背','04_肩肘','05_骨盆','06_手腕','抬臂','转身','07_指链','08_脊柱','09_承力管','10_屈指','11_指轴','12_接座','13_胸廓','14_肩壳'):
        file=R/(tag+'.png')
        fresh(file)
        size={'正面':(1320,2112),'背面':(1320,2112),'侧面':(1104,2112),'头部':(1200,1368),'07_指链':(1200,1200),'08_脊柱':(1000,1800),'09_承力管':(1350,900),'10_屈指':(1200,1200)}.get(tag,(1200,1000) if '_' in tag else (1040,1220))
        stills[tag]=inspect(file,*size)
    fresh(R/'BL01_彩色三视图.png')
    plate=inspect(R/'BL01_彩色三视图.png',3072,2048,8)
    video=R/'BL01_动作检查.mp4'
    fresh(video)
    for frame in range(48):
        image=D/'cache'/'motion'/f'{frame:03d}.png'
        fresh(image)
        inspect(image,800,800)
    cmd=['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries',
         'stream=width,height,nb_read_frames,duration,r_frame_rate','-of','json',str(video)]
    info=json.loads(subprocess.check_output(cmd))['streams'][0]
    assert (int(info['nb_read_frames']),float(info['duration']),info['width'],info['height'])==(48,4.,800,800)
    for name,count in (('render',20),('motion',48)):
        log=(C/(name+'.log')).read_text(encoding='utf8',errors='ignore')
        assert 'Cycles OptiX' in log and log.count("Saved: '")==count
    grade=load('colour')
    delta={name:[grade[k][name]['distance_rgb'] for k in ('v3/renders','renders') if k in grade] for name in grade['renders']}
    assert len(delta)==5 and all(len(pair)==2 and all(map(math.isfinite,pair)) for pair in delta.values())
    report=dict(stills=stills,plate=plate,normal=normal,movie=info,old_and_new_rgb_distance=delta)
    for name in ('liner_poses','digit_clearance'):
        fresh(C/(name+'.json'))
    liner=load('liner_poses');digits=load('digit_clearance')
    assert set(liner)==set(v['frames']) and len(digits)==2
    assert all(row['overlaps']==0 and row['vertices']==v['liner_vertices'] for row in liner.values())
    assert all(set(hand)==set(liner) and not any(hand.values()) for hand in digits.values())
    report.update(liner_passes=len(liner),finger_poses=sum(map(len,digits.values())),
                  joints_tested=len(f['finger_rotation_mm']))
    fresh(C/'spine.json')
    dorsal=load('spine')
    report['spine_contrast']={k:row['median_contrast'] for k,row in dorsal.items()}
    if 'v2/renders' in dorsal:
        assert dorsal['renders']['median_contrast']>dorsal['v2/renders']['median_contrast']
    print('Spine median luma difference',report['spine_contrast'])
    (C/'release.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('Verified',len(stills),'stills and motion',info)
    print('RGB distances',delta)
if __name__=='__main__':audit()
