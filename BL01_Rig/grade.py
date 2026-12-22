"""Use the five published rectangles on corresponding, uniformly scaled orthographic views.
No warping, local feature alignment, shifting or optimisation of colour samples.
"""
from pathlib import Path
import json,sys
from PIL import Image
import numpy as np

D=Path(__file__).resolve().parent
book=D.parent/'设计规范'/'白翎-BL01-戰姬設計規範'
spec=json.loads((book/'讀圖資料.js').read_text('utf-8').split('=',1)[1].strip().rstrip(';'))
metric=json.loads((D/'checks/standard.json').read_text('utf8'))
def stat(p):
    p=p.reshape(-1,3).astype(float)
    if not len(p):return None
    mid=np.floor(.5+np.median(p,0)).astype(int)
    lum=p@np.array([.2126,.7152,.0722])
    return dict(rgb=mid.tolist(),hex='#%02X%02X%02X'%tuple(mid),range=np.percentile(lum,[5,50,95]).round(2).tolist())
def blue(img):
    return img[:,:,2].astype(float)-img[:,:,0]>45
def diff(target,actual):
    if not target or not actual:return None
    return round(float(np.linalg.norm(np.array(target['rgb'])-actual['rgb'])),2)
def read(dirname):
    ref=np.asarray(Image.open(book/'原圖/彩色生成圖.png').convert('RGB'))
    samples={}
    crown=metric['crown_mm'] if dirname=='v1/renders' else metric['crown_after_mm']
    mm=(crown-metric['pelvis_mm'])/(spec['base']-spec['wire'][0]['top'])
    views={label:Image.open(D/dirname/(label+'.png')).convert('RGB') for label in ['正面','侧面']}
    for sw in spec['swatches']:
        x,y,w,h=sw['rect']
        label,u0=('正面',297) if x<585 else ('侧面',750)
        src=ref[y:y+h,x:x+w]
        target=stat(src)
        assert target['hex']==sw['hex']
        img=views[label]
        W,H=img.size
        s=mm*H/1209
        left=(x-u0)*s+W/2
        top=H/2+(553-crown)*H/1209+(y-31)*s
        box=(left,top,left+w*s,top+h*s)
        patch=np.asarray(img.resize((w,h),Image.Resampling.BOX,box=box))
        actual=stat(patch)
        record=dict(view=label,reference_rect=sw['rect'],render_box=list(box),
                    target=target,actual=actual,distance_rgb=diff(target,actual))
        if sw['part']=='頸側管路':
            ta,ac=blue(src),blue(patch)
            sample=stat(src[ta]);res=stat(patch[ac])
            record['blue_subset']=dict(criterion='B minus R > 45 in both images',
                target=sample,actual=res,distance_rgb=diff(sample,res),
                reference_fraction=round(float(ta.mean()),4),actual_fraction=round(float(ac.mean()),4))
        samples[sw['part']]=record
        print(dirname,sw['part'],label,sw['hex'],actual['hex'],record['distance_rgb'],record.get('blue_subset',{}).get('actual_fraction',''))
    return samples
def spine_read(dirname):
    # The two versions share the same Back projection and rig. Never seek a brighter pixel.
    im=np.array(Image.open(D/dirname/'背面.png').convert('RGB'))
    y,x=np.indices(im.shape[:2])
    dx=abs(x+.5-im.shape[1]/2)*1209./im.shape[0]
    z=553+(im.shape[0]/2-y-.5)*1209./im.shape[0]
    value=im@np.array([.2126,.7152,.0722])
    rows=[]
    for centre,_,width in np.load(D/'cache/body_v3.npz')['spine']:
        band=abs(z-centre)<width*.31
        body=float(np.median(value[band&(dx<9.)]))
        cavity=float(np.median(value[band&(dx>18.)&(dx<21.)]))
        rows.append([round(float(centre),2),round(body,2),round(cavity,2),round(body-cavity,2)])
    return dict(columns=['z_mm','vertebra_Yprime','cavity_Yprime','signed_difference'],stations=rows,
                median_contrast=float(np.median(np.array(rows)[:,3])))

def outline():
    # Same 432 mm orthographic field for both renders. Trace the visible edge, including fibres.
    from scipy.ndimage import median_filter
    rows=np.arange(80,824,3)
    curves={}
    for label,folder in [('V3','v3/renders'),('V4','renders')]:
        if label=='V3' and not (D/folder/'04_肩肘.png').exists():
            saved=(D/'checks/outline.js').read_text(encoding='utf8').split('=',1)[1].strip().rstrip(';')
            curves[label]=json.loads(saved)[label]
            continue
        image=np.asarray(Image.open(D/folder/'04_肩肘.png').convert('RGB'),dtype='f')
        assert image.shape==(1000,1200,3)
        bg=np.median(image[:,-50:],axis=(0,1))
        fg=np.max(np.abs(image-bg),axis=2)>15
        assert np.all(fg[rows].any(1)) and not fg[rows,-30:].any()
        edge=1199-np.argmax(fg[:,::-1],axis=1)
        curves[label]=np.column_stack([median_filter(edge,13)[rows],rows]).tolist()
    (D/'checks'/'outline.js').write_text('window.BLContour='+json.dumps(curves)+';\n',encoding='utf8')

if __name__=='__main__':
    prior=[p for p in ('v1/renders','v2/renders','v3/renders','checks/first_pass','checks/pre_edge','checks/prefilm') if all((D/p/(v+'.png')).exists() for v in ('正面','侧面'))]
    data={name:read(name) for name in prior+(sys.argv[1:] or ['renders'])}
    (D/'checks/colour.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    if 'renders' in data:
        outline()
        fields={p:spine_read(p) for p in ('v2/renders','v3/renders','renders') if (D/p/'背面.png').exists()}
        print('Spine',[(p,k['median_contrast']) for p,k in fields.items()])
        (D/'checks/spine.json').write_text(json.dumps(fields,indent=2),encoding='utf8')
        report=[dict(part=part,ref=row['target']['hex'],previous=data['v3/renders'][part]['actual']['hex'] if 'v3/renders' in data else None,
                     latest=row['actual']['hex'],distance=row['distance_rgb']) for part,row in data['renders'].items()]
        (D/'checks/colour.js').write_text('window.BLColour='+json.dumps(report,ensure_ascii=False)+';\n',encoding='utf8')
