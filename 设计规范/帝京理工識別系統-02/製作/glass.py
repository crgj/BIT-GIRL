"""以已確認的 L07 為母版。固定字級、字距比與文字基線，不做單軸變形。"""
from identity import *
from book import image
import json
import tempfile
PHRASES=[
 ('ELECTRO OPTICS','光電實驗室','L07'),
 ('DIJING TECH','帝京理工','DIT'),
 ('OPTOELECTRONICS','光電學院','SOE'),
 ('HEAVY INDUSTRIES','帝京重工','DHI'),
 ('CORE ASSEMBLY','核心組裝廠','H04'),
 ('OPTICAL LINK','光纖介面','B02')]
PARAMETERS={'canvas':[1200,800],'ink':WHITE,'font':'Dijing Relay TC','primary_size':74,'tracking':2.6,
          'primary_baseline':352,'chinese_size':21,'chinese_tracking':3,'chinese_baseline':396,
          'code_size':20,'code_tracking':2.3,'code_baseline':395,'max_width':912}
def glass(a,i=0,col=WHITE,x=600,y=352):
    en,zh,code=PHRASES[i]
    scale=min(1,912/width(en,74,tr=2.6))
    w=width(en,74*scale,tr=2.6*scale)
    a.text(x-w/2,y,en,74*scale,col,tr=2.6*scale)
    a.b(x-w/2+2,y+44,zh,21,col,tr=3)
    a.text(x+w/2-1,y+43,code,20,col,align='r',tr=2.3)
    return w
def export_glass():
    folder=ROOT/'玻璃字標'
    folder.mkdir(exist_ok=True)
    records=[]
    for i,(en,zh,code) in enumerate(PHRASES):
        a=Draw(1200,800)
        w=glass(a,i)
        a.save('玻璃字標/'+code+'-全幅定位.svg',en+' / '+zh+' / '+code)
        for k,c in [('反白',WHITE),('墨色',BLACK)]:
            a=Draw(round(w)+18,120)
            glass(a,i,c,a.w/2,62)
            a.save(f'玻璃字標/{code}-{k}.svg',en+' / '+zh+' / '+code)
        records.append(dict(id=code,zh=zh,en=en,width=w,x=600-w/2))
    (folder/'規格.json').write_text(json.dumps({'layout':PARAMETERS,'examples':records},indent=2,ensure_ascii=False),encoding='utf8')
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'units.pdf'
        cv=Canvas(str(p),pagesize=(1200,800),invariant=1)
        a=Draw(1200,800,BLACK,cv)
        for j,(en,zh,code) in enumerate(PHRASES):
            x=600*(j%2);y=j//2*(800/3)
            if j%2==0:a.rect(x,y,600,800/3,STEEL if j==2 else BLACK)
            else:a.rect(x,y,600,800/3,PAPER if j==3 else WHITE)
            cv.saveState()
            cv.translate(x+15,800-y-800/3+18)
            cv.scale(.475,.475)
            glass(Draw(1200,500,None,cv),j,BLACK if j%2 else WHITE,y=252)
            cv.restoreState()
        cv.showPage();cv.save()
        subprocess.run(['pdftoppm','-r','108','-singlefile','-png',str(p),str(ROOT/'06-玻璃字標組')],check=True)
if __name__=='__main__':export_glass()
