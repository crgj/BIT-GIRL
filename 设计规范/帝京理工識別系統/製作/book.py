"""帝京理工識別設計圖冊。向量頁面，保留可選文字及研究連結。"""
from assets import *
import re,subprocess
W,H=1200,800
OUT=ROOT/'帝京理工｜識別設計圖冊.pdf'

def cross(a,x,y,c=M):
    a.rect(x-6,y-.5,12,1,c);a.rect(x-.5,y-6,1,12,c)

def page(cv,i,title,en,dark=False):
    bg,col,low,rule,acc=(K,P,M,G,R) if dark else (P,K,DK,LT,RED)
    a=Draw(W,H,bg,cv)
    mark(a,49,32,27,0,col)
    a.text(91,54,'DJIT',19,col,tr=1.2)
    a.b(192,53,title,18,col)
    a.text(1150,53,en,15,col,tr=1.6,align='r')
    a.rect(50,80,1100,1,rule)
    a.rect(50,738,1100,1,rule)
    a.b(49,772,'帝京理工    /    視覺識別參考設計',14,low)
    a.text(1149,772,f'{i:02}    /    12',14,col,align='r',tr=1)
    a.rect(1023,761,13,10,acc)
    cv.bookmarkPage(str(i));cv.addOutlineEntry(title,str(i))
    return a

def inset(a,x,y,w,h,z,draw,*args):
    a.cv.saveState()
    a.cv.translate(x,a.H-y-h*z)
    a.cv.scale(z,z)
    draw(Draw(w,h,None,a.cv),*args)
    a.cv.restoreState()
def cover(cv):
    a=Draw(W,H,K,cv)
    cv.bookmarkPage('1');cv.addOutlineEntry('帝京理工', '1')
    a.rect(0,0,1200,10,R)
    a.text(56,74,'DJIT    /    IDENTITY SYSTEM',17,P,tr=1.2)
    a.b(1143,75,'視覺識別參考設計    /    第一版',18,P,align='r')
    a.rect(56,105,1088,1,G)
    for x in (56,1144):
        for y in (200,577):cross(a,x,y,M)
    signature(a,90,275,228,0,P,R)
    a.rect(56,679,1088,1,G)
    for i,(zh,en) in enumerate([('字體與標誌','TYPE & MARKS'),('操作介面','INTERFACE'),('空間與設備標識','SIGNAGE')]):
        x=[56,455,832][i]
        a.text(x,733,f'0{i+1}',19,R)
        a.b(x+54,734,zh,18,P)
        a.text(x+55,759,en,13,M,tr=1.5)
    cv.showPage()

def marks(cv):
    a=page(cv,2,'標誌家族','01   /   MARK FAMILY')
    a.text(48,166,'帝京理工',60)
    a.b(1149,162,'共同冠頂固定在前六格。從下半部的輪廓辨認單位。',18,DK,align='r')
    for i,(zh,en,code,spot) in enumerate(NAMES):
        x=50+i*372
        a.rect(x,208,356,314,spot)
        a.text(x+20,241,f'0{i+1}',14)
        a.text(x+334,241,code,14,align='r')
        mark(a,x+92,283,172,i)
        signature(a,x+1,554,62,i)
        a.rect(x,647,356,1,LT)
        a.b(x,681,['五柱取自「帝」字，齊落在第 24 格。','中間的試管收在方形底座內。','寬底與粗腹板取自工字鋼截面。'][i],16)
        a.b(x,706,['用於總部入口、主畫面及院級文件。','用於實驗室門牌及檢測畫面。','用於組裝廠、設備銘牌及貨箱。'][i],15,DK)
    cv.showPage()

def grid(cv):
    a=page(cv,3,'網格與留白','01   /   CONSTRUCTION',True)
    for j in range(-3,28):
        pos=125+16*j
        a.rect(pos,139,.65,480,G)
        a.rect(77,187+16*j,480,.65,G)
    a.rect(125,187,384,384,DK,1)
    mark(a,125,187,384,0,P)
    for x in (77,557):
        for y in (139,619):cross(a,x,y,R)
    a.text(77,661,'24 x 24',22,R)
    a.b(557,661,'一格為 U，四周各留 3 U。',17,M,align='r')
    a.text(642,171,'DJIT',54,P)
    a.b(645,213,'橫式組合',23,P)
    a.b(645,249,'徽記寬 24 U。徽記與中文字標間隔 6 U。',17,M)
    a.b(645,279,'英文字距依單位名稱長度調整，左右對齊中文字面。',17,M)
    a.rect(645,327,502,163,G,1)
    signature(a,681,364,94,0,P,R)
    a.b(645,561,'縮小使用',23,P)
    a.b(645,597,'螢幕上徽記建議至少 24 px，橫式組合至少 400 px。',17,M)
    a.b(645,627,'小於此寬度時可保留單色徽記，另排單位名稱。',17,M)
    for i in range(3):mark(a,646+i*60,663,24,i,[R,C,Y][i])
    cv.showPage()

def typepage(cv):
    a=page(cv,4,'繁體標題字','01   /   TRADITIONAL CHINESE')
    a.text(46,341,'帝京理工',258)
    a.rect(50,365,1100,2,RED)
    a.text(50,401,'01    /    14.4 x 13 U',16,RED,tr=.7)
    a.b(1149,401,'沿用 1.3 中黑母版。主橫 1.2 U，外豎 1.35 U，字間 1 U。五豎齊底，右下保留內鉤。',16,DK,align='r')
    a.text(49,548,'實驗室重',124)
    a.b(50,614,'延伸四字',20)
    a.b(50,650,'「重」保留七條橫畫。「實、驗」的密集處收細筆畫。',16,DK)
    a.b(50,678,'八個專屬漢字只用水平與垂直線段，建議用於大標。',16,DK)
    a.rect(636,460,1,225,LT)
    a.b(676,494,'材料實驗室  /  核心組裝廠',32)
    a.b(676,546,'介面與說明文字',20)
    a.b(676,582,'小字統一使用 Noto Sans TC，維持原有字形。',16,DK)
    a.b(676,610,'帝京標題體以此字族補足日常用字，支援橫排。',16,DK)
    a.b(676,664,'字型共 20,749 個碼位，含 17,669 個統一漢字。',16,DK)
    cv.showPage()

def letters(cv):
    a=page(cv,5,'拉丁字母與設備碼','01   /   LATIN & NUMERALS',True)
    a.text(49,154,'DIJING DISPLAY TC',38,P,tr=2.5)
    a.b(1149,154,'中黑    /    SEMIBOLD    600',17,M,align='r')
    for j,s in enumerate(['ABCDEFGHIJKLM','NOPQRSTUVWXYZ','abcdefghijklm','nopqrstuvwxyz']):
        a.text(50,250+j*83,s,78,P,tr=10)
    import string
    a.text(52,535,' '.join(string.punctuation),22,M,tr=5)
    a.rect(50,559,1100,1,G)
    a.text(48,670,'0123456789',98,C)
    for j,(p,q) in enumerate([('0O','1Il'),('5S','B8'),('2Z','6G')]):
        x=950+j*73
        a.text(x,620,p,32,P)
        a.text(x,670,q,32,P)
    a.b(50,711,'數字等寬，每位 680 單位。零以方點標示。英文在 K、N、V 等字母保留必要斜筆。',16,M)
    cv.showPage()

def palette(cv):
    a=page(cv,6,'介面用色與圖示','02   /   COLOR & ICONS')
    for i,(name,eng,c) in enumerate([('碳黑','INK',K),('瓷白','PAPER',P),('朱紅','SIGNAL',R),('冰青','LAB',C),('琥珀','HEAVY',Y)]):
        x=50+220*i;ink=P if i==0 else K
        a.rect(x,120,220,177,c)
        if i==1:a.rect(x+1,121,218,175,LT,1)
        a.b(x+17,157,name,18,ink)
        a.text(x+17,235,eng,17,ink,tr=1)
        a.text(x+17,272,c,24,ink)
    a.b(50,341,'朱紅標示主操作。冰青與琥珀區分單位，狀態另附圖示及文字。',17)
    a.text(1149,341,'24 PX   /   2 PX',15,DK,align='r')
    for i,(k,n,_) in enumerate(ICONS):
        x=50+i%5*220;y=388+i//5*84
        a.rect(x,y,202,1,LT)
        icon(a,x+2,y+24,35,k)
        a.b(x+57,y+39,n,17)
        a.text(x+57,y+59,k.upper(),11,DK,tr=1)
    cv.showPage()

def components(cv):
    a=page(cv,7,'按鈕與輸入元件','02   /   CONTROLS',True)
    a.b(50,136,'主操作',24,P)
    a.b(1150,135,'每個操作區保留一個主按鈕。鍵盤焦點使用獨立外框。',16,M,align='r')
    for i,(zh,en) in enumerate(zip(STATES,STATE_EN)):
        x=56+i%3*374;y=176+i//3*122
        button(a,x,y,i)
        a.b(x,y+83,zh,16,P)
        a.text(x+62,y+82,en,13,M,tr=1)
    a.rect(50,418,1100,1,G)
    for i,(zh,en) in enumerate([('次要與警示操作','ACTIONS'),('模式與選項','SELECTION'),('進度與狀態','FEEDBACK')]):
        x=50+i*374
        a.b(x,467,zh,20,P)
        a.text(x,494,en,13,M,tr=1.5)
    for i,(s,k,c) in enumerate([('重設參數','reset',P),('中止測試','alert',R)]):
        y=528+i*79
        a.rect(51,y,207,54,c,1.5)
        a.b(67,y+33,s,17,c)
        icon(a,217,y+15,24,k,c)
    a.rect(424,528,276,54,G,1)
    a.rect(424,528,138,54,C)
    a.b(493,562,'自動',17,K,align='c')
    a.b(631,562,'手動',17,P,align='c')
    a.rect(424,621,25,25,C)
    icon(a,426,622,21,'check')
    a.b(467,640,'寫入測試紀錄',17,P)
    a.text(798,563,'68%',35,C)
    a.rect(798,579,305,6,G);a.rect(798,579,207,6,C)
    icon(a,798,618,28,'alert',Y);a.b(841,639,'待確認  /  REVIEW',17,Y)
    cv.showPage()

def console(cv):
    a=page(cv,8,'實驗室控制台','02   /   TELEMETRY',True)
    a.rect(50,118,1100,574,SL)
    a.rect(50,118,1100,3,C)
    mark(a,78,145,33,1,C)
    a.text(129,174,'帝京實驗室',26,P)
    a.text(326,171,'L07    /    MATERIALS LAB',15,M,tr=.8)
    a.b(1120,174,'模擬模式     /     SIMULATION',15,C,align='r')
    a.rect(50,203,1100,1,G)
    a.rect(50,204,566,488,K)
    for x in (83,581):
        for y in (236,655):cross(a,x,y,M)
    target(a,332,441,185)
    a.text(103,259,'CX-07',15,P,tr=.7)
    a.text(558,642,'AXIS   XY',12,M,align='r')
    a.b(660,276,'磁軸承校準',36,P)
    a.text(661,309,'BEARING CALIBRATION',15,C,tr=1.7)
    for i,(s,v) in enumerate([('試件編號   /   SAMPLE','DJ-07-042'),('軸心偏移   /   OFFSET','0.08 mm'),('試件溫度   /   TEMP','22.4 °C')]):
        y=375+62*i
        a.b(660,y,s,16,M)
        a.text(1104,y,v,23,P,align='r')
        a.rect(660,y+20,444,1,G)
    a.rect(661,591,201,54,M,1)
    a.b(678,625,'重設參數',17,P);icon(a,820,606,24,'reset',P)
    button(a,896,591,0)
    a.b(50,722,'可操作版本見「介面 / 控制台.html」。本頁為情境設計，畫面數據均為虛構。',15,M)
    cv.showPage()

def signage(cv,i):
    a=page(cv,9+i,['實驗室與通道','重工與設備'][i],['03   /   LABORATORY','03   /   HEAVY INDUSTRIES'][i])
    order=[[0,4,2],[1,3,5]][i]
    inset(a,50,117,960,360,.86,sign,order[0])
    for j,k in enumerate(order[1:]):
        x=50+j*558
        inset(a,x,478,960,360,.565,sign,k)
        a.b(x,712,SIGNS[k],15,DK)
    x=920
    a.text(x,151,['L07','H04'][i],36)
    a.b(x,195,['材料實驗室','核心組裝廠'][i],23)
    a.rect(x,224,225,2,K)
    for j,line in enumerate([['冰青色標示研究區。','樓層放在編號上方，','靠近後再讀房名和用途。','','受限區以鎖形與文字提示，','保留獨立的門禁編號。'],
                             ['琥珀色標示生產區。','廠號在門楣上放大，','設備與運輸箱共用型號。','','銘牌另列批次、序號和版次，','方便辨認同型的不同組件。']][i]):
        a.b(x,261+29*j,line,16,DK)
    cv.showPage()

def gate(a):
    # 正投影場景，門楣、門扇、檢修條與導光槽依相同節距排列。
    a.rect(0,0,W,H,'#252C2D')
    for i in range(13):
        x=i*98-37
        a.rect(x,0,95,736,['#343D3D','#303839','#333C3D'][i%3])
        for j in range(0,736,98):
            a.rect(x,j,95,2,K)
            for u in (7,85):a.rect(x+u,j+8,3,3,DK)
    for x in [0,944]:
        for j in range(4):
            a.rect(x,220+j*21,256,13,K)
            a.rect(x,230+j*21,256,3,DK)
    a.rect(246,109,708,638,K)
    a.rect(258,122,684,605,'#1E2628')
    a.rect(279,135,642,568,'#515A57')
    a.rect(291,147,618,562,K)
    for x in [304,603]:
        a.rect(x,252,293,462,'#3C4545')
        a.rect(x+10,263,273,446,'#454F4E')
        for j in (288,355,611,662):
            a.rect(x+11,j,271,4,'#252D2D')
            a.rect(x+11,j+4,271,1,'#75807C')
        for j in range(8):
            a.rect(x+69+21*j,303,12,35,'#222829')
        for u in [18,268]:
            for j in [273,372,591,644,680]:a.ring(x+u,j,3,'#202C2E',2)
    for x in [265,924]:
        a.rect(x,274,11,338,K)
        a.rect(x+2,277,7,164,Y)
        a.rect(x+2,445,7,164,Y)
    for x in (192,974):
        a.rect(x,0,34,722,'#13191A')
        a.rect(x+4,0,18,706,'#4D5554')
        for j in range(3):a.rect(x-4,164+211*j,42,14,K)
    mark(a,325,170,53,2,Y)
    a.text(402,214,'帝京重工',41,P)
    a.text(882,208,'DIJING HEAVY INDUSTRIES',14,P,align='r',tr=1.2)
    a.text(443,538,'H',160,Y,align='c')
    a.text(764,538,'04',160,Y,align='c')
    for x in [319,617]:
        a.rect(x,560,260,5,Y)
    a.b(450,594,'核心組裝廠',18,P,align='c')
    a.text(748,594,'CORE ASSEMBLY',14,P,align='c',tr=2)
    a.rect(560,401,23,98,K);a.rect(617,401,23,98,K)
    for x in [567,624]:a.rect(x,413,9,74,'#7A8380')
    for x in [0,1016]:
        a.rect(x,0,184,151,K)
        for j in range(5):a.rect(x+4,15+26*j,167,8,G)
    a.rect(5,357,172,270,'#283030')
    a.text(90,434,'B3',76,P,align='c')
    a.b(90,476,'生產區',22,P,align='c')
    a.text(90,510,'PRODUCTION',11,M,align='c',tr=1.5)
    icon(a,63,546,54,'right',Y)
    a.rect(1051,381,92,139,K)
    a.rect(1060,393,74,80,SL)
    icon(a,1076,409,42,'lock',Y)
    a.rect(1061,488,72,6,R)
    a.rect(0,711,1200,89,'#212728')
    a.rect(0,718,1200,3,DK)
    for x in (146,1046):
        a.rect(x,731,10,69,Y)
    a.rect(146,734,908,3,Y)
    for x in [12,1069]:
        for j in range(6):a.rect(x+20*j,751,10,23,Y)
    a.text(600,775,'DHI     /     ASSEMBLY HALL     04',17,M,align='c',tr=2)
    a.rect(19,39,210,59,K)
    a.rect(953,39,231,59,K)
    a.b(38,76,'場景試排    /    廠房立面',19,P)
    a.text(1163,76,'ELEVATION    11   /   12',15,Y,tr=1,align='r')

def research(cv):
    a=page(cv,12,'案例索引','04   /   REFERENCES')
    a.b(50,137,'點選名稱可開啟原始案例。完整觀察與延伸建議見「案例研究.md」。',18,DK)
    data=(ROOT/'案例研究.md').read_text(encoding='utf8')
    links=[re.search(r'\]\((https?://[^)]+)',part)[1] for part in data.split('### ')[1:]]
    assert len(links)==10
    for j,(src,idea) in enumerate([('華康新綜藝體','方整字面與筆畫密度'),('華康電晶體','窄欄用字及幾何轉折'),('Oxanium','拉丁字標的折角'),('JetBrains Mono','易混字元與數字零'),('Pentagram   /   MIT Media Lab','母標與研究組共用網格'),('Komatsu','重工字標的識別特徵'),('日本設計中心   /   古川製作所','廠區內外連續導視'),('エスト   /   稻垣鐵工','高位廠名與建築編碼'),('Siemens iX','按鈕層級與操作狀態'),('Territory Studio   /   The Martian','主控室與單機畫面分工')]):
        x=50+(j//5)*559;y=186+(j%5)*94
        a.rect(x,y,534,1,LT)
        a.text(x,y+37,f'{j+1:02}',16,RED)
        a.b(x+60,y+38,src,20)
        a.b(x+60,y+68,idea,16,DK)
        icon(a,x+494,y+24,24,'right',RED)
        cv.linkURL(links[j],(x,H-y-81,x+530,H-y-4),relative=0)
    a.b(50,688,'字體基底    /    Noto Sans TC    ·    SIL Open Font License 1.1',16,RED)
    cv.linkURL('https://github.com/google/fonts/tree/main/ofl/notosanstc',(50,100,585,135))
    a.b(50,718,'本冊為《理工戰姬》概念設計。英文全稱、部門、編碼和場景均供試排，標識未經工業安全認證。',15,DK)
    cv.showPage()

def book():
    cv=Canvas(str(OUT),pagesize=(W,H),invariant=1,pageCompression=1)
    cv.setTitle('帝京理工｜識別設計圖冊')
    cv.setAuthor('理工戰姬  /  DJIT')
    for fn in (cover,marks,grid,typepage,letters,palette,components,console):fn(cv)
    for i in range(2):signage(cv,i)
    cv.bookmarkPage('11');cv.addOutlineEntry('廠房立面','11')
    gate(Draw(W,H,K,cv))
    cv.showPage()
    research(cv)
    cv.save()
    for i,key in [(1,'識別主視覺'),(2,'標誌家族'),(8,'控制台預覽'),(11,'重工廠房')]:
        subprocess.run(['pdftoppm','-f',str(i),'-l',str(i),'-singlefile','-png','-r','108',str(OUT),str(ROOT/key)],check=True)
if __name__=='__main__':book()
