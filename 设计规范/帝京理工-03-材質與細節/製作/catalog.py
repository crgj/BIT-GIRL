"""Compose an editable plate with the very same source as the production artwork."""
from badges import render
from details import LABELS,detail,INK as DECAL_INK,SNOW as DECAL_WHITE
from vector import Draw
from crest import INK,SNOW,emblem,FROST
def catalogue():
    a=Draw(1680,1196,INK)
    emblem(a,60,52,88,SNOW,FROST)
    a.text(186,88,'OPTICAL COMPONENTS',35,SNOW,tr=1.5)
    a.b(1608,86,'帝京理工　／　機身標記與印字',20,SNOW,align='r')
    a.rect(60,156,1560,1,'#576473')
    for k,(group,(cat,w,h,names)) in enumerate(LABELS.items()):
        y=156+246*k
        if k==2:a.rect(0,y,1680,1196-y,'#E7EBEF')
        if k==1 or k==3:a.rect(60,y,1560,1,'#576473' if k==1 else '#A9B3BD')
        colour=DECAL_WHITE if k<2 else DECAL_INK
        muted='#AAC1D4' if k<2 else '#3E556C'
        a.b(62,y+52,cat,19,muted,tr=2.8)
        for j,name in enumerate(names):
            key=group+str(j+1).zfill(2)
            part=Draw(w,h);detail(part,key,colour)
            x=60+265*j
            scale=min(220/w,110/h)
            a.svg.append(f'<g transform="translate({x+(220-w*scale)/2} {y+133-h*scale/2}) scale({scale})">')
            a.svg.extend(part.svg);a.svg.append('</g>')
            a.text(x+6,y+217,key,15,muted,tr=1)
            a.b(x+216,y+217,name,15,muted,align='r')
    render(a,'應用/元件一覽','機身標記與印字 · DIT',1680)
if __name__=='__main__':catalogue()
