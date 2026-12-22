"""Verify the published movie by decoding it independently of the Blender process."""
from pathlib import Path
import json, subprocess as sp
import numpy as np
D=Path(__file__).resolve().parent
target=D/'renders/BL01_多视角动作.mp4'
def verify(movie):
    if not movie.is_file(): raise FileNotFoundError(movie)
    probe=sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',str(movie)])
    meta=json.loads(probe)
    stream=next(s for s in meta['streams'] if s['codec_type']=='video')
    keys=['width','height','avg_frame_rate','codec_name','pix_fmt','duration','nb_frames']
    report={key:stream[key] for key in keys}
    assert (stream['width'],stream['height'],stream['avg_frame_rate'])==(1080,1350,'24/1')
    assert float(stream['duration'])==12 and int(stream['nb_frames'])==288
    assert stream['codec_name']=='h264' and stream['pix_fmt']=='yuv420p'
    starts=[0,52,112,154,214]
    assert [round(float(ch['start_time'])*24) for ch in meta['chapters']]==starts
    frames=sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(movie),'-map','0:v:0','-vf',
          'scale=216:270:flags=area,format=gray','-pix_fmt','gray','-f','rawvideo','pipe:1'])
    decoded=np.frombuffer(frames,'uint8').reshape(-1,270,216)
    assert len(decoded)==288
    assert np.std(decoded,axis=(1,2)).min()>12
    delta=np.abs(np.diff(decoded.astype('i2'),axis=0)).mean((1,2))
    assert np.min(delta)>.015,'Repeated frames'
    report['decoded']=len(decoded)
    report['transition_MAD']=[round(float(delta[cut-1]),3) for cut in starts[1:]]
    report['shots']=[]
    for start,stop in zip(starts,starts[1:]+[288]):
        changes=delta[start:stop-1]
        assert np.percentile(changes,70)>.5,'Static shot'
        report['shots'].append(dict(first=start+1,last=stop,mean_difference=round(float(changes.mean()),3),
                                    max_difference=round(float(changes.max()),3)))
    # Three wider shots share a static camera-ray backdrop. Inspect the outer 2% for clipping.
    wide=np.r_[52:112,154:214,214:288]
    border=np.ones(decoded.shape[1:],bool)
    border[5:-5,4:-4]=False
    strip=decoded[wide][:,border].astype('i2')
    abnormal=(abs(strip-np.median(strip,axis=0))>24).sum(axis=1)
    report['wide_border_frames']=(wide[abnormal>4]+1).tolist()
    print(json.dumps(report,ensure_ascii=False))
    return report

if __name__=='__main__':
    info=verify(target)
    (D/'checks/film_verify.json').write_text(json.dumps(info,indent=2),encoding='utf8')
