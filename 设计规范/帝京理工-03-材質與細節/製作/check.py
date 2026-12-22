"""驗收真實貼圖，從跨邊界相鄰像素與內部一步梯度比較接縫。"""
from pathlib import Path
import numpy as np, cv2, json
ROOT=Path(__file__).resolve().parents[1]
def pixels(p):
    return cv2.imdecode(np.fromfile(str(p),dtype=np.uint8),cv2.IMREAD_UNCHANGED)
def check_maps():
    lib=ROOT/'材質'
    items=json.loads((lib/'materials.json').read_text('utf8'))
    assert len(items)>=6
    for item in items:
        src=lib/item['id']
        edges=[]
        for kind in ['Color','Roughness','NormalGL','Height']+item['extra']:
            p=src/(kind+'.png')
            a=pixels(p)
            assert a.shape[:2]==(2048,2048) and a.min()<a.max(),p
            if kind=='Height':assert a.dtype==np.uint16
            if kind=='NormalGL':
                norm=np.linalg.norm((a.astype('f')-127.5)/127.5,axis=2)
                assert np.abs(norm-1).max()<.008 and a[:,:,0].min()>=127
            a=a.astype('f')
            for row in (a,np.swapaxes(a,0,1)):
                delta=np.mean(abs(row[1:]-row[:-1]).reshape(2047,-1),axis=1)
                seam=abs(row[-1]-row[0]).mean()
                ratio=seam/max(1.e-5,delta.max())
                assert ratio<1.2,(p,ratio)
                edges.append(float(ratio))
        print(item["id"],'2048²  GL  16-bit  max seam/internal peak %.4f'%max(edges))
if __name__=='__main__':check_maps()
