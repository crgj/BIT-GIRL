from pathlib import Path
import json,sys,datetime as dt
D=Path(__file__).resolve().parent
def update(stage,task,preview=None,*,movie=None):
 p=D/'checks/status.js'
 info=json.loads(p.read_text(encoding='utf-8').split('=',1)[1]) if p.exists() else {'events':[]}
 stamp=dt.datetime.now().strftime('%H:%M:%S')
 info['stage']=int(stage)
 info['events'].insert(0,[stamp,task])
 if movie:info['movie']=movie
 else:info.pop('movie',None)
 if preview:info['preview']=preview
 temp=p.with_suffix('.tmp')
 temp.write_text('window.BLStatus='+json.dumps(info,ensure_ascii=False),encoding='utf8')
 temp.replace(p)
if __name__=='__main__':update(*sys.argv[1:])
