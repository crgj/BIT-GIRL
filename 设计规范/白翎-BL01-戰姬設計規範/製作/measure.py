"""Read-only measurements of the two BL-01 reference plates, at their native scale.
Run with Python 3.11 + numpy + Pillow + opencv-python. Original images are never written.
"""
from verify import ROOT, EXPECTED, originals
import json
import numpy as np
import cv2
from PIL import Image

# Source coordinates. The column boundaries are in the two empty gutters on both plates.
VIEWS=[(0,585),(585,951),(951,1536)]
SAMPLES=[
    ('面甲','珠白陶層',274,83,60,24),
    ('胸前肌束','乳白纖維',320,446,26,12),
    ('腕箍','半透明扣件',714,778,45,11),
    ('頸側管路','藍色液芯',738,266,8,28),
    ('肩殼','石墨編織',720,392,29,24),
]

def boxes(gray):
    result=[]
    for left,right in VIEWS:
        mask=(gray[:,left:right]<205).astype(np.uint8)
        _,_,stats,_=cv2.connectedComponentsWithStats(mask,connectivity=8)
        x,y,w,h,_=map(int,stats[1+np.argmax(stats[1:,cv2.CC_STAT_AREA])])
        result.append({'left':x+left,'right':x+left+w-1,'top':y,'bottom':y+h-1})
    return result

def describe(image):
    patches=[]
    for part,name,x,y,w,h in SAMPLES:
        area=image[y:y+h,x:x+w].reshape(-1,3)
        color=np.floor(np.median(area,axis=0)+.5).astype(int)
        patches.append({'part':part,'name':name,'rect':[x,y,w,h],
                        'hex':'#%02X%02X%02X'%tuple(color)})
    return patches

def read_plates():
    originals()
    wire,colour=[np.asarray(Image.open(ROOT/'原圖'/f).convert('RGB')) for f in EXPECTED]
    gray=cv2.cvtColor(wire,cv2.COLOR_RGB2GRAY)
    outlines=boxes(gray)
    # Use the darkest row at the chin seam and the last silhouette row along the centre.
    chin=int(gray[240:260,283:312].mean(1).argmin())+240
    base=int(np.flatnonzero(gray[850:880,275:316].mean(1)<205)[-1])+850
    top=outlines[0]['top']
    return {'views':[(0,wire.shape[1]),*VIEWS],
            'wire':outlines,'colour':boxes(cv2.cvtColor(colour,cv2.COLOR_RGB2GRAY)),
            'chin':chin,'base':base,'span':round((base-top)/(chin-top),2),
            'swatches':describe(colour),'masters':EXPECTED}

if __name__=='__main__':
    data=read_plates()
    (ROOT/'讀圖資料.js').write_text('const BL01 = '+json.dumps(data,indent=2,ensure_ascii=False)+';\n',encoding='utf-8')
