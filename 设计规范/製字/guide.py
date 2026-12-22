# /// script
# requires-python = ">=3.11,<3.12"
# dependencies = [
#   "fonttools==4.62.0", "numpy==2.3.5", "opencv-python==4.13.0.92",
#   "pillow==12.3.0", "reportlab==4.4.9", "shapely==2.1.2"
# ]
# ///
"""由字型與原始量測資料排版繁體規範，使用 Windows 內建正黑體。"""
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from measure import POSTER
from typeface import (OUT, GLYPHS, W, H, ADV, GAP, REGULAR, DISPLAY, ULTRA,
                      VERSION, width, contours, export)
from check import SEMIBOLD_FONT, verify

PAGE = (1040, 735)
END = 984
INK, PAPER, RED = '#141617', '#F8F7F2', '#D03B14'
DIM, LINE, GHOST = '#535A5D', '#BCBEBB', '#E3E4DF'
ICE, ACCENT = '#F9F8F3', '#FF673B'
BOOK = OUT.parent / '重啟｜繁體標題字規範.pdf'
SOURCE = 'https://www.xiaohongshu.com/discovery/item/6b1a31d6000000000c00f2f4'


def fonts():
    base = Path(os.environ.get('WINDIR', 'C:/Windows'))/'Fonts'
    for name, path in [('body',base/'msjh.ttc'), ('bold',base/'msjhbd.ttc'),
                       ('mono',base/'consola.ttf'), ('sans',base/'arialbd.ttf'),
                       ('trial', SEMIBOLD_FONT)]:
        pdfmetrics.registerFont(TTFont(name, str(path)))


def rect(x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, PAGE[1]-y-h, w, h, fill=1, stroke=0)


def line(x, y, x2, y2, color=LINE, weight=.7, dash=None):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(weight)
    c.setDash(dash or [])
    c.line(x, PAGE[1]-y, x2, PAGE[1]-y2)
    c.setDash([])


def label(x, y, text, size=16, font='body', color=INK, align='left', limit=None):
    tw = pdfmetrics.stringWidth(text, font, size)
    if limit is not None and tw > limit:
        raise ValueError((text, tw, limit))
    if align=='right':
        x -= tw
    elif align=='center':
        x -= tw/2
    if not (0 <= x and x+tw <= PAGE[0]+.1 and size*.65 <= y <= PAGE[1]):
        raise ValueError((text,x,tw,y))
    missing = [v for v in text if not pdfmetrics.getFont(font).face.charToGlyph.get(ord(v))]
    if missing:
        raise ValueError((font,missing))
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    c.drawString(x,PAGE[1]-y,text)


def para(x, y, lines, size=15, step=25, color=DIM, limit=445):
    for i, s in enumerate(lines):
        label(x, y+step*i, s, size, 'body', color, limit=limit)


def piece(shape, x, y, u, color):
    p = c.beginPath()
    for ring in contours(shape):
        for index, (a,b) in enumerate(ring):
            (p.lineTo if index else p.moveTo)(x+a*u, PAGE[1]-y-b*u)
        p.close()
    c.setFillColor(HexColor(color))
    c.drawPath(p, stroke=0, fill=1, fillMode=0)


def lettering(word, x, y, u, color=INK, face=REGULAR):
    for i, ch in enumerate(word):
        piece(face.glyphs[ch],x+i*face.advance*u,y,u,color)


def head(n, name, dark=False):
    fg = ICE if dark else INK
    rect(0,0,*PAGE,INK if dark else PAPER)
    for i in range(4):
        rect(56, 30+i*5, 20, 2.5, ACCENT if dark else RED)
    label(89,45,'理工戰姬',15,'bold',fg)
    label(184,45,'繁體標題字規範',14,'body',fg)
    label(853,45,name,14,'bold',fg,'right')
    label(END,45,f'0{n}   /   08',14,'mono',fg,'right')
    line(56,65,END,65,'#484D4E' if dark else INK,1)


def foot(text,dark=False):
    col='#C0C4C4' if dark else DIM
    line(56,673,END,673,'#484D4E' if dark else LINE)
    label(56,701,text,12,'body',col,limit=740)
    label(END,701,'LG REBOOT STUDY    V'+VERSION,12,'mono',col,'right')
    c.showPage()


def heading(title, sub=None):
    label(55,126,title,35,'bold')
    if sub:
        label(END,124,sub,15,'body',DIM,'right',425)


def dim(x,y,w,txt):
    line(x,y,x+w,y,RED,1)
    for a in (x,x+w):
        line(a,y-4,a,y+4,RED,1)
    label(x+w/2,y-9,txt,13,'mono',RED,'center')


def front():
    head(1,'字樣總覽',True)
    label(56,119,'帝京理工    /    中黑',18,'bold',ICE)
    label(END,119,'四字橫排     /     60.6 × 13 U',15,'body',ICE,'right')
    u=928/DISPLAY.span('帝京理工')
    y=164
    lettering('帝京理工',56,y,u,ICE,DISPLAY)
    for pos in (y,y+H*u):
        line(29,pos,43,pos,ACCENT,1.4)
        line(997,pos,1011,pos,ACCENT,1.4)
    for i in range(1,4):
        a=56+(i*DISPLAY.advance-DISPLAY.gap)*u
        rect(a,y+H*u+15,DISPLAY.gap*u,2.5,ACCENT)
    line(56,449,END,449,'#484D4E')
    label(56,489,'帝京理工    /    標準',16,'bold',ICE)
    lettering('帝京理工',56,517,8.6,ICE)
    for i,(title,value) in enumerate([('中黑字面','14.4 × 13 U'),('主橫 / 主豎','1.2 / 1.35 U'),('字間淨空','1 U')]):
        label(638,536+i*42,title,14,'body',ICE)
        label(END,536+i*42,value,17,'mono',ICE,'right')
    foot('兩版均只用橫豎。中黑版用於主標題，標準版保留母字比例。橙色底線標出中黑版的字間淨空。',True)


def reference(d):
    head(2,'原稿量測')
    heading('用七條橫畫定出一格','右欄為標準版尺寸。中黑版沿用相同的字高單位。')
    # PDF 中直接裁切原有的影像顯示範圍，不重畫或改色。
    c.saveState()
    p=c.beginPath()
    p.rect(56, PAGE[1]-391, 450, 225)
    c.clipPath(p,stroke=0)
    with Image.open(POSTER) as img:
        c.drawImage(ImageReader(img),56-315,PAGE[1]-166+195-1398,1080,1398)
    c.restoreState()
    label(56,419,'原帖首圖局部',14,'bold')
    label(506,419,' × '.join(map(str,d['image_wh']))+' px',13,'mono',DIM,'right')
    p=d['primary']
    label(56,484,'U = H / 13',40,'mono')
    para(56,524,['「重」有七橫，橫畫之間有六道空隙。把這十三段',
                 '等分，就能用字面高度 H 算出筆寬 U。'],16,27)
    for i in range(13):
        rect(56+i*34,584,34,23,INK if i%2==0 else GHOST)
        label(73+i*34,601,str(i+1),12,'mono',ICE if i%2==0 else DIM,'center')
    label(56,637,'七筆實畫與六段留白各佔 1 U。',14,'body',DIM)
    x=555
    label(x,181,'測量項目',14,'bold',DIM)
    label(852,181,'原圖像素',14,'bold',DIM,'right')
    label(END,181,'製字規格',14,'bold',RED,'right')
    box_w, box_h = p['boxes_xywh'][0][2:]
    rows=[('單字寬 × 高',f'{box_w} × {box_h}','12.3 × 13 U'),
          ('橫畫厚度',f"{p['horizontal_px']:g}",'1 U'),
          ('中豎寬度',f"{p['vertical_px']:g}",'1 U'),
          ('橫畫間淨空',f"{p['clear_px']:g}",'1 U'),
          ('相鄰橫畫中心距',f"{p['pitch_px']:.2f}",'2 U'),
          ('兩字邊界間距',str(p['gap_px']),'1.5 U')]
    for i,(a,b,z) in enumerate(rows):
        yy=198+i*48
        line(x,yy,END,yy)
        label(x,yy+30,a,16,'body')
        label(852,yy+30,b,17,'mono',INK,'right')
        label(END,yy+30,z,17,'mono',RED,'right')
    line(x,486,END,486)
    label(x,523,'量測的限制',17,'bold')
    lo, hi = d['sensitivity']
    delta = max(abs(a[k]-b[k]) for case in (lo, hi)
                for a,b in zip(p['boxes_xywh'],case['boxes_xywh']) for k in (2,3))
    para(x,554,[f"原圖筆畫略厚於空隙。以灰階 {p['threshold']} 分界，改用 {lo['threshold']} 或",
                f"{hi['threshold']} 後，字面寬高的變動不超過 {delta} px。製字時取整。",
                '原圖橫畫裡的 REBOOT 只作為排版裝飾。'],15,26,limit=430)
    c.linkURL(SOURCE,(56,20,480,60),relative=0,thickness=0)
    foot('參考來源    小紅書原帖第 1 張 ·《記憶奇旅 3》海報。點此開啟原帖。')


def structure():
    head(3,'繁體結構')
    heading('「重」定節奏，「啟」分左右','以字面左上角為原點，向右為 x，向下為 y。')
    u=25
    x=520-width('重啟')*u/2
    y=210
    for j, ch in enumerate('重啟'):
        a=x+j*ADV*u
        dim(a,181,W*u,'12.3 U')
        for k in range(14):
            line(a,y+k*u,a+W*u,y+k*u,LINE,.55)
        for k in [*range(13),W]:
            line(a+k*u,y,a+k*u,y+H*u,LINE,.55)
        lettering(ch,a,y,u)
    for j in range(14):
        if j%2==0 or j==13:
            label(x-15,y+j*u+4,str(j),11,'mono',DIM,'right')
    line(x-51,y,x-51,y+H*u,RED,1)
    for yy in (y,y+H*u):
        line(x-55,yy,x-47,yy,RED,1)
    label(x-63,y+H*u/2+4,'13 U',13,'mono',RED,'right')
    dim(x+W*u,181,GAP*u,'1.5 U')
    rect(x+5.65*u,y,u,H*u,RED)
    line(x+6.15*u,y-6,x+6.15*u,y+H*u+7,ACCENT,.7,[3,3])
    a=x+ADV*u
    rect(a,y,u,H*u,RED)
    for h,tx in ((2,'2 U'),(5,'5 U'),(7,'7 U')):
        line(a+W*u+6,y+h*u,886,y+h*u,RED,.8)
        label(897,y+h*u+4,'y = '+tx,12,'mono',RED)
    line(56,565,501,565)
    line(538,565,END,565)
    label(56,594,'重   /   一條中豎貫穿七橫',18,'bold')
    label(538,594,'啟   /   戶、口與攵',18,'bold')
    para(56,621,['中軸在 x = 6.15 U。七橫自 y = 0 起，每隔 2 U 畫一筆。',
                 '左右外豎由 y = 4 至 9 U，圍出四個等大的長方形。'],14,23)
    para(538,621,['左側收至 5.8 U 寬，頂橫接長豎，口框從 y = 7 U 起。',
                  '右側攵為繁體轉寫時加入的部件，沿用第一版字形。'],14,23)
    foot('橙色標示兩條主豎。右側尺寸對應戶部橫畫與口框的上緣。「帝京」取自第 2 頁海報的直角結構。')

def test_title():
    head(4,'標準版對照')
    heading('海報母字與「帝京」','沿用原圖的通欄長橫，以直角折筆收尾。')
    u, y = 16, 201
    a = END-width('帝京')*u
    label(56,176,'原圖輪廓重繪',15,'bold',DIM)
    label(a,176,'帝京    /    標準',15,'bold',RED)
    label(END,176,'12.3 × 13 U',14,'mono',DIM,'right')
    lettering('重启',56,y,u)
    lettering('帝京',a,y,u)
    # 以橫畫上緣為共同的定位基準。
    for k in (0,2,4,7):
        h=y+k*u
        if k != 4:
            line(56+width('重启')*u+6,h,498,h,RED,1)
        line(542,h,a-6,h,RED,1)
        label(520,h+4,f'{k} U',12,'mono',RED,'center')
    for i in (0,1):
        x=a+(ADV*i+W/2)*u
        line(x,y+6*u,x,y+H*u+9,ACCENT,.85,[3,3])
    for x,caption,lines in [
        (56,'帝   /   兩點接入長橫',['兩短豎把第二橫與冖接起來，圍出一道高 1 U 的長孔。',
                            '冖與巾的兩對豎線齊底。巾部左右各收 2 U，右端回折。']),
        (a,'京   /   口框撐滿字面',['口框占滿 12.3 U，從 y = 4 延伸至 8 U，內白高 2 U。',
                          '下方兩筆向外平伸後直落到底，中豎向左回鉤。'])]:
        line(x,446,x+width('帝京')*u,446)
        label(x,478,caption,18,'bold')
        para(x,510,lines,14,24,limit=417)
    line(56,578,END,578)
    label(56,617,'可見字寬',16,'bold')
    label(190,618,'4 × 12.3 U + 3 × 1.5 U = 53.7 U',21,'mono')
    label(END,608,'字高 130 px 時，可見字寬為 537 px。',15,'body',DIM,'right')
    label(END,633,'加上兩端各 7.5 px 邊距，排版寬為 552 px。',15,'body',DIM,'right')
    foot('橙色數字標示橫畫上緣的 y 座標，虛線標示中軸。寬度以標準版「帝京理工」四字計算。')


def display_detail():
    head(5,'中黑版構字')
    heading('「帝」的五條豎線齊底','兩側豎畫對稱，中豎略寬，右下保留短鉤。')
    u=24
    x,y=56,201
    dim(x,181,DISPLAY.span("帝")*u,'14.4 U')
    dim(x+DISPLAY.advance*u,181,DISPLAY.span("帝")*u,'14.4 U')
    lettering('帝京',x,y,u,INK,DISPLAY)
    base=y+H*u
    line(43,base,783,base,RED,1.2)
    for pos in (0,2.2,6.5,10.85,13.05):
        a=x+pos*u
        line(a,base+1,a,base+9,RED,1.2)
        label(a,base+26,f'{pos:g}',11,'mono',RED,'center')
    for i,(item,val) in enumerate([('字面高度','13 U'),('外豎寬度','1.35 U'),('最窄留白','0.8 U'),
                                  ('字間淨空','1 U'),('底線','y = 13 U')]):
        top=y+10+i*64
        line(796,top,END,top)
        label(796,top+30,item,14,'body',DIM)
        label(END,top+30,val,16,'mono',INK,'right')
    label(56,574,'帝   /   外框與巾部同時落底',17,'bold')
    para(56,606,['外豎從 y = 4 U 起，內豎從 y = 7.4 U 起。',
                 '圖下數字為各豎畫左緣的 x 座標，單位為 U。'],14,24)
    label(542,574,'京   /   口框壓低，兩側落底',17,'bold')
    para(542,606,['口框內白高 1.2 U，兩側短橫由 y = 8.7 U 向外轉折。',
                 '中豎與左右折筆各隔 0.85 U，底部向左回鉤。'],14,24)
    foot('中黑版重新安排內白。字面高 130 px 時，雙字可見寬 298 px，四字可見寬 606 px，四字排版寬 616 px。')


def more():
    head(6,'標準版擴字')
    heading('理工戰姬','保留部件的開口與交叉，密字也能沿用相同筆寬。')
    rect(0,161,1040,296,INK)
    u=928/width('理工戰姬')
    lettering('理工戰姬',56,197,u,ICE)
    for i,ch in enumerate('理工戰姬'):
        x=56+i*ADV*u
        r=GLYPHS[ch].area/(W*H)
        label(x,497,ch,17,'bold')
        label(x+W*u,497,f'{r:.1%}',16,'mono',RED,'right')
        rect(x,513,W*u,4,GHOST)
        rect(x,513,W*u*r,4,RED)
    label(56,563,'筆畫少的字，保留大塊留白',18,'bold')
    para(56,595,['「工」只有三筆，著墨率低於「理」。兩字共用頂線、',
                 '底線與筆寬，讓疏密差異自然保留。'],15,26)
    label(538,563,'筆畫多的字，先檢查內白',18,'bold')
    para(538,595,['「戰」上方兩個口各留 1 U 方孔，戈部保留交叉與回鉤。',
                  '「姬」的女旁在下方交叉，右部小框與外豎間隔 1 U。'],15,26)
    foot('著墨率為筆畫聯集面積除以單字字面面積，僅供比較疏密。本頁「理工戰姬」沿用第一版。')


def practice(data):
    head(7,'中黑版驗收')
    heading('按成品尺寸檢查字樣','三組試排使用字型 LG Reboot Study SemiBold。')
    for j,(ppem,top) in enumerate([(138,160),(69,343),(51,457)]):
        bg=INK if j!=1 else GHOST
        fg=ICE if j!=1 else INK
        h=ppem*H/ADV
        bh=h+42
        rect(56,top,928,bh,bg)
        label(78-ppem*.5/ADV,top+21+ppem*11.6/ADV,'帝京理工',ppem,'trial',fg)
        label(956,top+bh/2-3,f'H {h:.0f} px',17,'mono',fg,'right')
        label(956,top+bh/2+19,f'{ppem} ppem',12,'mono',fg,'right')
    label(56,588,'排版設定',17,'bold')
    para(56,615,['中黑版已含 1 U 字距，軟體字距設為 0。四周至少留 2 U。',
                 '「工」的頂橫厚 1.35 U、底橫厚 1.65 U，中豎寬 1.8 U。'],14,23)
    label(538,588,'最小試排',17,'bold')
    para(538,615,['建議字面高至少 48 px。檢查「帝」的橫孔仍然通透、',
                  '「京」的兩側折筆與中豎分離，並確認「理」保留四格。'],14,23)
    for i, entries in data['SemiBold']['components_holes_by_ppem'].items():
        assert len(entries)==4 and i in (51,69,138)
    foot('尺寸為指定字型像素大小下的換算值。三檔光柵測試均保留四字的筆畫連通數與封閉內白數。')


def preview(word,light=False):
    # 單色預覽由相同的向量外框直接輸出。
    global c
    with tempfile.TemporaryDirectory() as tmp:
        sample=Path(tmp)/'sample.pdf'
        paper_width=DISPLAY.span(word)*20+160
        c=Canvas(str(sample), pagesize=(paper_width,480),invariant=1)
        c.translate(0,480-PAGE[1])
        rect(0,0,paper_width,480,ICE if light else INK)
        lettering(word,80,110,20,INK if light else ICE,DISPLAY)
        c.showPage()
        c.save()
        suffix='黑字預覽' if light else '反白預覽'
        subprocess.run(['pdftoppm','-singlefile','-png','-r','90',str(sample),
                        str(OUT/f'{word}-{suffix}')],check=True)


def compare_weights():
    head(8,'同高比較')
    heading('特黑與中黑','同樣的字高與底線，改變長橫、外豎和內白的比例。')
    for y,face,desc in [(165,ULTRA,'前版  /  特黑'),(410,DISPLAY,'主標  /  中黑')]:
        label(56,y+10,desc,15,'bold',INK if face is ULTRA else RED)
        label(END,y+10,'主橫 1.6 U   外豎 1.8 U' if face is ULTRA else '主橫 1.2 U   外豎 1.35 U',14,'body',DIM,'right')
        lettering('帝京理工',56,y+36,15,INK,face)
    foot('中黑版將主橫與外豎各收細 25%，字面由 14 U 放寬至 14.4 U。「帝」五豎齊底，「京」口框內白增至 1.2 U。')


def build():
    global c
    export()
    data=verify()
    fonts()
    c=Canvas(str(BOOK),pagesize=PAGE,invariant=1)
    c.setTitle('重啟｜繁體標題字規範')
    c.setAuthor('理工戰姬')
    front()
    reference(data)
    structure()
    test_title()
    display_detail()
    more()
    practice(data)
    compare_weights()
    c.save()
    for title in ('帝京','帝京理工'):
        preview(title)
    preview('帝京理工', True)


if __name__=='__main__':
    build()
