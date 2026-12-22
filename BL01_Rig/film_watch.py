from progress import D,update
import time,re
stamp=(D/'BL01_白翎.blend').stat().st_mtime
def saved(name):
    path=D/'checks'/name
    return re.findall(r"Saved: '([^']+)'",path.read_text('utf8',errors='ignore')) if path.exists() and path.stat().st_mtime>=stamp else []
last=None
for _ in range(1200):
    shots=saved('render.log')
    frames=saved('motion.log')
    key=(len(shots),len(frames)//5)
    if shots and key!=last:
        media='renders/'+shots[-1].split(chr(92))[-1]
        if frames: media='cache/motion/'+frames[-1].split(chr(92))[-1]
        update(5,f'V4 输出　静帧 {len(shots)} / 20　动作 {len(frames)} / 48',media)
        last=key
    if len(shots)==20 and len(frames)==48:
        update(5,'静帧、短片均已渲染结束。正在核对输出与检视页面。','renders/正面.png|renders/侧面.png|renders/背面.png')
        break
    time.sleep(2)
