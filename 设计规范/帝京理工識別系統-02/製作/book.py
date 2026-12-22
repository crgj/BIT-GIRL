"""帝京理工機務識別 / 10 頁圖冊與獨立應用版面。"""
from identity import *
from PIL import Image
from reportlab.lib.utils import ImageReader
from pathlib import Path
import tempfile
W,H=1200,800
PDF=ROOT/'帝京理工｜字體與標識 02.pdf'
LINKS=[
'https://www.bit.edu.cn/gbxxgk/xxzc_sjb/index.htm',
'https://www.bit.edu.cn/gbxxgk/dqgz_sjb/a173964.htm',
'https://www.bit.edu.cn/xsw/zygg/b2d1615e212b482191491a8365638fc1.htm',
'https://opt.bit.edu.cn/kxyj/kypt/d6bbe75a30614770844e8ab46da9b085.htm',
'https://www.bit.edu.cn/xww/lgxb21/a170201.htm',
'https://www.ndc.co.jp/en/projects/furukawa/',
'https://www.pinterest.com/pin/959477895685222422/']
def image(a,path,x,y,w,h):
    p=ROOT/path
    with Image.open(p) as im:sw,sh=im.size
    z=max(w/sw,h/sh)
    a.cv.saveState()
    clip=a.cv.beginPath();clip.rect(x,a.H-y-h,w,h)
    a.cv.clipPath(clip,stroke=0)
    a.cv.drawImage(str(p),x+(w-sw*z)/2,a.H-y-h+(h-sh*z)/2,width=sw*z,height=sh*z)
    a.cv.restoreState()
def place(a,x,y,w,h,z,func,*args):
    c=a.cv
    c.saveState();c.translate(x,a.H-y-h*z);c.scale(z,z)
    func(Draw(w,h,None,c),*args)
    c.restoreState()
def line(a,x,y,w,col=LINE):a.rect(x,y,w,.86,col)
def colortag(a,x,y,col,txt):
    a.rect(x,y,15,15,col)
    a.text(x+25,y+13,txt,14,col,tr=1.2)
def start(cv,i,title,en,dark=False):
    c=WHITE if dark else BLACK
    a=Draw(W,H,BLACK if dark else PAPER,cv)
    dit_logo(a,52,39,76,c)
    a.text(174,64,en,15,c,tr=1.8)
    a.b(1149,64,title,17,c,align='r')
    line(a,52,98,1096,LOW if dark else LINE)
    a.text(52,762,'DIJING   /   02',12,ICE if dark else LOW,tr=1.3)
    a.text(1149,762,f'{i:02}    /    10',13,c,align='r',tr=1.1)
    return a
def title(cv,i,title):
    cv.bookmarkPage(str(i));cv.addOutlineEntry(title,str(i))
def cover(cv,lab=False):
    a=Draw(W,H,None,cv)
    image(a,'場景/L07.png',0,0,W,H)
    if lab:
        z=74
        labname='ELECTRO OPTICS'
        w=width(labname,z,tr=2.6)
        a.text((W-w)/2,352,labname,z,WHITE,tr=2.6)
        a.b((W-w)/2+2,396,'光電實驗室',21,WHITE,tr=3)
        a.text((W+w)/2-1,395,'L07',20,WHITE,align='r',tr=2.3)
    else:
        a.text(600,348,'帝京理工',109,WHITE,align='c',tr=12)
        en=UNITS[0][1]
        z=21.1
        a.text(600,396,en,z,WHITE,tr=(495-width(en,z))/(len(en)-1),align='c')
    cv.showPage()
def institution(cv):
    a=start(cv,2,'院校對照','INSTITUTION')
    a.b(52,167,'北京理工大學',32)
    a.text(54,203,'BEIJING INSTITUTE OF TECHNOLOGY',14,LOW,tr=1.6)
    a.text(655,167,'帝京理工大學',33,BLACK,tr=2)
    a.text(657,203,UNITS[0][1],14,LOW,tr=1.6)
    line(a,53,229,499);line(a,657,229,492)
    a.rect(53,246,499,281,'#FFFFFF')
    image(a,'依據/BIT-校徽原圖.jpg',181,267,244,243)
    a.rect(657,246,492,281,BLACK)
    official(a,770,277,266,WHITE,FROST)
    a.b(53,572,'BIT   /   真實院校',19)
    a.b(657,572,'DIT   /   虛構院校提案',19)
    for j,(l,r) in enumerate([
        ('校徽以中英文校名環繞樹形校標。下方的寶塔山、','兩組弧線由中軸向外展開，底部保留「帝」的直筆。'),
        ('延河大橋和 1940，記錄學校的延安淵源。','冰藍三角標記中心。中英文校名分兩行水平排列。'),
        ('校史館記載，北理工是新中國第一所國防工業院校。','小尺寸使用單色圖形。DIT 縮寫用於日常導視。')]):
        a.b(53,612+j*27,l,15.7,LOW);a.b(657,612+j*27,r,15.7,LOW)
    a.b(53,708,'來源　北京理工大學〈標誌及釋義〉、現行章程及校史館。左圖為校方原圖，僅供研究對照。',14,LOW)
    for j,k in enumerate([1,0,2]):cv.linkURL(LINKS[k],([53,326,409][j],85,[326,409,514][j],107))
    cv.showPage()
def primary(cv):
    a=start(cv,3,'主字標','WORDMARK')
    a.text(45,392,'帝京理工',244,BLACK,tr=12.2)
    line(a,52,441,1096)
    a.text(50,523,'DIJING',62,BLACK,tr=6)
    a.text(1149,517,'INSTITUTE OF TECHNOLOGY',27,BLACK,align='r',tr=2.5)
    line(a,52,579,1096)
    lock(a,54,629,314)
    a.b(503,648,'五豎齊底，保持「帝」的重量。',19)
    a.b(503,685,'橫畫與外豎延續中黑母版。主標字距為字身的 5%，折角只做小幅過渡。',16,LOW)
    cv.showPage()
def type_sheet(cv):
    a=start(cv,4,'機務體字樣','DIJING RELAY TC',True)
    a.text(50,209,'帝京理工大學',75,WHITE,tr=4)
    a.text(1149,209,'光電學院',75,WHITE,tr=4,align='r')
    a.text(50,291,'帝京重工',55,ICE,tr=4)
    a.text(1149,291,'光電實驗室',55,ICE,tr=4,align='r')
    line(a,52,338,1096,LOW)
    for j,s in enumerate(['ABCDEFGHIJKLM','NOPQRSTUVWXYZ']):
        a.text(51,424+j*77,s,65,WHITE,tr=8)
    a.text(53,581,'abcdefghijklmnopqrstuvwxyz',46,ICE,tr=5)
    a.text(53,692,'0123456789',82,WHITE,tr=4)
    a.b(1148,654,'顯示字重 600   /   英數與十三個專屬漢字',16,ICE,align='r')
    a.b(1148,687,'字母 E 留出三道水平光帶。數字採等寬排版。',16,ICE,align='r')
    cv.showPage()
def returnmark(cv):
    a=start(cv,5,'短幅標記與編號','OPTICAL MARK')
    a.rect(52,160,344,258,WHITE)
    image(a,'依據/字形參考.png',69,226,309,125)
    key(a,512,229,229,BLACK)
    a.text(858,352,'10',157,BLACK)
    for x,n,c in zip([52,460,841],['01   /   圖像參考','02   /   短幅標記','03   /   工位字碼'],[
        ['截圖亮部約 114 × 26 px。','合併外框的寬高比約 4.38。'],
        ['保留回折和短斜端，重畫為 100 × 53。','縮短水平直段，圓角與線寬獨立控制。'],
        ['數字 0 的外框比例約 1.06。','標記與編號分開，避免誤讀。']]):
        a.b(x,471,n,19)
        for i,t in enumerate(c):a.b(x,511+i*29,t,15.6,LOW)
    line(a,52,586,1096)
    for j,s in enumerate(['L07','H04','01','10','OC-07']):
        a.text([47,303,548,719,1148][j],693,s,66,BLACK,align='r' if j==4 else 'l')
    cv.showPage()
def units(cv):
    a=start(cv,6,'單位與組合標誌','UNIT MARKS')
    for j,(zh,en,k) in enumerate(UNITS):
        x=52+j%2*561;y=134+j//2*290
        a.rect(x,y,535,208,BLACK if j in (0,3) else WHITE)
        lock(a,x+46,y+56 if j!=2 else y+65,440,j,WHITE if j in (0,3) else BLACK)
        a.text(x,y+243,k,17,BLACK,tr=1)
        a.b(x+90,y+243,['校級識別','光學鏡片與狹縫','光路折返標記','雙腹板工字鋼'][j],16,LOW)
    cv.showPage()
def casing(cv):
    a=Draw(W,H,None,cv)
    image(a,'場景/OC07.png',0,0,W,H)
    # 文字與符號為獨立的 PDF 向量層。
    place(a,126,231,252,222,1.12,decal,BLACK)
    logo(a,128,637,42,0,BLACK)
    a.text(185,665,'帝京理工',23,BLACK,tr=1)
    a.b(130,702,'光電學院   /   光電實驗室',13,BLACK)
    micro(a,669,652,82,16,BLACK)
    a.text(751,699,'H04   ·   02',14,BLACK,tr=.74,align='r')
    cv.showPage()
def signage(cv):
    a=start(cv,9,'空間與裝備標識','SIGN SYSTEM')
    place(a,52,139,1120,360,1096/1120,sign,0)
    place(a,52,521,1120,360,535/1120,sign,1)
    a.rect(52,521,535,360*535/1120,LINE,1)
    place(a,613,521,1120,360,535/1120,sign,2)
    cv.showPage()
def motion(cv):
    a=start(cv,10,'光纖接入標誌','OPTICAL LINK')
    image(a,'動效/frame224.png',22,140,580,580)
    a.text(667,244,'L07',78,BLACK,tr=1)
    a.text(669,295,'OPTICAL LINK',24,BLACK,tr=2.2)
    a.b(670,362,'纖束伸展，兩側分流。端點展開後，',18,STEEL)
    a.b(670,395,'光環收束到校標，琥珀色只停留在光端。',18,STEEL)
    for i,(f,t) in enumerate([(37,'01.23'),(93,'03.10'),(140,'04.67')]):
        x=667+161*i
        image(a,f'動效/frame{f:03}.png',x,455,150,150)
        a.text(x+10,637,t+' s',15,BLACK,tr=1)
    a.b(667,704,'8 秒   /   30 fps   /   960 × 960   /   無聲',15,LOW)
    cv.linkURL(LINKS[6],(667,85,1066,121))
    cv.showPage()
def render_pdf():
    cv=Canvas(str(PDF),pagesize=(W,H),invariant=1,pageCompression=1)
    cv.setTitle('帝京理工｜字體與標識 02');cv.setAuthor('DIT / Design archive')
    for i,(name,fn) in enumerate([('帝京理工',cover),('院校對照',institution),('主字標',primary),('機務體',type_sheet),
         ('短幅與數字',returnmark),('單位標識',units),('器材貼標',casing),('實驗室玻璃',lambda c:cover(c,True)),('空間標識',signage),('光纖動效',motion)],1):
        title(cv,i,name);fn(cv)
    cv.save()
    for i,k in [(1,'01-帝京理工'),(3,'02-主字標'),(6,'03-單位識別'),(7,'04-微型貼標'),(8,'05-實驗室')]:
        subprocess.run(['pdftoppm','-f',str(i),'-l',str(i),'-singlefile','-png','-r','108',str(PDF),str(ROOT/k)],check=True)
if __name__=='__main__':render_pdf()
