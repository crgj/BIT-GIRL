"""橫向提案板。用相同的字體和繪製函式直接排出總覽。"""
from book import *

def overview(proof=None):
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'board.pdf'
        cv=Canvas(str(path),pagesize=(1500,1180),invariant=1)
        a=Draw(1500,1180,K,cv)
        a.rect(0,0,1500,8,R)
        a.text(57,61,'DJIT     /     INDUSTRIAL IDENTITY',19,P,tr=1.2)
        a.b(1443,61,'理工戰姬    /    視覺識別設計',20,P,align='r')
        a.rect(57,90,1386,1,G)
        signature(a,56,149,205,0,P,R)
        a.rect(1041,133,1,237,G)
        for j,t in enumerate(['Aa  01', 'Bb  23','Cc  45']):
            a.text(1110,199+j*76,t,66,[P,M,DK][j])
        for i,(zh,en,abbr,tint) in enumerate(NAMES):
            x=57+466*i
            a.rect(x,417,454,196,tint)
            mark(a,x+34,463,104,i)
            a.text(x+178,511,zh,43,K)
            a.text(x+180,552,abbr,21,K,tr=1.5)
        a.b(57,674,'核心校準',22,P)
        a.text(212,673,'BEARING CALIBRATION',15,M,tr=1.3)
        a.b(810,674,'空間標識',22,P)
        a.text(953,673,'FACILITY SIGNAGE',15,M,tr=1.3)
        a.rect(57,702,722,444,SL)
        a.rect(57,702,722,3,C)
        a.rect(73,720,353,408,K)
        for x in [97,402]:
            for y in [744,1103]:cross(a,x,y,DK)
        target(a,249,923,144,C,G)
        a.text(453,782,'CX-07',41,P)
        a.b(454,828,'材料實驗室  /  L07',20,C)
        for j,(lab,num) in enumerate([('偏移','0.08 mm'),('溫度','22.4 °C')]):
            y=900+65*j
            a.b(454,y,lab,19,M)
            a.text(745,y,num,23,P,align='r')
            a.rect(454,y+22,291,1,G)
        a.rect(454,1037,291,64,R)
        a.b(471,1076,'開始校準',22,K)
        icon(a,698,1054,30,'right',K)
        inset(a,810,702,960,360,.66,sign,0)
        inset(a,810,955,960,360,.529,sign,1)
        a.rect(1332,955,112,190,Y)
        for j,k in enumerate(['flask','core','factory']):icon(a,1369,979+53*j,38,k)
        cv.showPage()
        cv.save()
        subprocess.run(['pdftoppm','-singlefile','-png','-r','36' if proof else '90',str(path),str(proof or ROOT/'系統總覽')],check=True)
if __name__=='__main__':overview()
