from vector import *
import json
ICONS=[
 ('grid','總覽','3 3 10 3 10 10 3 10 3 3;14 3 21 3 21 10 14 10 14 3;3 14 10 14 10 21 3 21 3 14;14 14 21 14 21 21 14 21 14 14'),
 ('scan','掃描','3 9 3 3 9 3;15 3 21 3 21 9;21 15 21 21 15 21;9 21 3 21 3 15;5 12 19 12'),
 ('core','核心','5 5 19 5 19 19 5 19 5 5;9 9 15 9 15 15 9 15 9 9;9 1 9 4;15 1 15 4;9 20 9 23;15 20 15 23;1 9 4 9;1 15 4 15;20 9 23 9;20 15 23 15'),
 ('flask','實驗','7 3 17 3;9 3 9 10 4 18 4 21 20 21 20 18 15 10 15 3;7 15 17 15'),
 ('factory','廠房','3 21 3 4 7 4 7 13 14 9 14 13 21 9 21 21 3 21;7 17 9 17;11 17 13 17;15 17 17 17'),
 ('access','門禁','4 21 4 3 20 3 20 21;9 21 9 8 15 8 15 21;2 21 22 21;11 14 13 14'),
 ('lock','鎖定','4 11 20 11 20 21 4 21 4 11;8 10 8 4 16 4 16 10;12 14 12 18'),
 ('unlock','解鎖','4 11 20 11 20 21 4 21 4 11;8 10 8 4 16 4 16 7;12 14 12 18'),
 ('alert','警示','12 3 22 21 2 21 12 3;12 10 12 15;12 17 12 19'),
 ('check','完成','3 12 9 18 21 6'),
 ('right','前往','2 12 21 12;13 4 21 12 13 20'),
 ('reset','重設','3 10 8 5 19 5 19 19 5 19 5 15;3 3 3 10 10 10'),
 ('pause','暫停','8 4 8 20;16 4 16 20'),
 ('play','啟動','6 3 20 12 6 21 6 3'),
 ('tune','調節','2 7 7 7;12 7 22 7;7 4 12 4 12 10 7 10 7 4;2 17 13 17;18 17 22 17;13 14 18 14 18 20 13 20 13 14'),
 ('signal','訊號','4 21 4 16;9 21 9 12;14 21 14 8;19 21 19 3'),
 ('files','紀錄','5 3 15 3 19 7 19 21 5 21 5 3;14 3 14 8 19 8;8 12 16 12;8 16 14 16'),
 ('temp','溫度','15 14 18 17 18 21 6 21 6 17 9 14 9 3 15 3 15 14;12 9 12 18;18 5 22 5;18 10 21 10'),
 ('exit','離開','11 3 3 3 3 21 11 21;9 12 21 12;16 7 21 12 16 17'),
 ('close','關閉','4 4 20 20;4 20 20 4')]
def icon(a,x,y,s,key,col=K):
    for pairs in next(p for k,n,p in ICONS if k==key).split(';'):
        pts=iter(map(int,pairs.split()))
        a.line([(x+s*i/24,y+s*j/24) for i,j in zip(pts,pts)],col,s/12)
STATES=['預設','懸停','按下','焦點','載入','停用']
STATE_EN=['DEFAULT','HOVER','PRESSED','FOCUS','LOADING','DISABLED']
FILL=[R,'#FF7354','#DA3D1A',R,SL,G]
def button(a,x,y,i):
    fill=FILL[i]
    ink=K if i<4 else (P if i==4 else M)
    if i==3:a.rect(x-4,y-4,216,62,C,2)
    a.rect(x,y,208,54,fill)
    a.b(x+17,y+33,'校準中' if i==4 else '開始校準',17,ink)
    if i==4:
        for j in range(7):a.rect(x+159+j*5,y+21,3,13,R if j<4 else G)
    else: icon(a,x+166,y+15+(i==2)*2,24,'right',ink)

SIGNS=['材料實驗室','核心組裝廠','受限通道','設備銘牌','樓層索引','運輸箱噴印']
def sign(a,i):
    ink=[K,Y,P,P,K,K][i]; bg=[P,K,SL,K,P,Y][i]
    a.rect(0,0,960,360,bg)
    if i in (0,1):
        lab=i==0
        a.rect(0,0,326,360,C if lab else Y)
        mark(a,28,27,62,i+1,K)
        a.text(292,69,'B2' if lab else 'B3',35,K,align='r')
        a.text(22,268,'L07' if lab else 'H04',136,K,fit=282)
        a.text(32,322,'RESEARCH' if lab else 'PRODUCTION',16,K,tr=3)
        a.rect(362,93,559,2,ink)
        a.text(362,61,NAMES[i+1][0],28,ink)
        a.text(921,58,NAMES[i+1][1],14,ink,align='r',tr=1)
        a.b(359,203,'材料實驗室' if lab else '核心組裝廠',88,ink)
        a.text(363,258,'MATERIALS LAB' if lab else 'CORE ASSEMBLY',29,ink,tr=1.3)
        a.b(363,323,'試片分析區   /   SAMPLE ANALYSIS' if lab else '二號產線   /   LINE 02',21,ink)
        icon(a,854,257,64,'right',ink)
    elif i==2:
        a.rect(0,0,960,17,R)
        for j in range(7):a.rect(30+j*29,47,16,38,R)
        icon(a,62,130,126,'lock',P)
        a.rect(255,46,2,275,M)
        a.text(298,77,'DJIT    /    ACCESS    03',26,R,tr=1.2)
        a.b(292,203,'限授權人員通行',84,P)
        a.text(297,261,'AUTHORIZED PERSONNEL ONLY',25,P,tr=1.2)
        a.b(298,318,'請感應識別證    /    PRESENT YOUR BADGE',21,M)
        a.text(127,316,'G-03',24,M,align='c')
    elif i==3:
        a.rect(15,15,930,330,P,2)
        mark(a,46,40,67,2,Y)
        a.text(135,82,'帝京重工',41,P)
        a.text(136,109,'DIJING HEAVY INDUSTRIES',13,P,tr=.65)
        a.text(900,102,'CX-07',74,P,align='r')
        a.rect(45,131,870,3,Y)
        a.b(46,188,'磁軸承總成   /   MAGNETIC BEARING ASSEMBLY',29,P)
        for j,(name,val) in enumerate([('製造批次  LOT','B3-04'),('序列號  SERIAL','DJ-07-042'),('修訂  REV','03')]):
            x=47+[0,271,662][j]
            a.rect(x,214,[247,365,205][j],1,M)
            a.b(x,252,name,21,M)
            a.text(x,310,val,39,P)
        for x in (29,931):
            for y in (29,331):a.ring(x,y,5,P,2)
    elif i==4:
        a.rect(0,0,258,360,R)
        mark(a,33,29,67,0,K)
        a.text(32,237,'B2',117,K)
        a.b(37,316,'樓層索引   /   INDEX',21,K)
        for j,(n,z,e) in enumerate([('L07','材料實驗室','MATERIALS LAB'),('L12','低溫測試室','CRYOGENICS'),('G03','轉運通道','TRANSFER CORRIDOR')]):
            y=120*j
            a.text(287,y+77,n,38,K)
            a.b(444,y+58,z,36,K)
            a.text(446,y+90,e,16,K,tr=.64)
            icon(a,861,y+32,57,'right',K)
            if j<2:a.rect(286,y+119,640,2,K)
    elif i==5:
        a.rect(23,23,914,314,K,6)
        mark(a,56,58,119,2,K)
        a.text(209,127,'帝京重工',79,K)
        a.text(211,173,'DIJING HEAVY INDUSTRIES',19,K,tr=1.1)
        a.rect(52,207,852,5,K)
        a.text(52,304,'H04   /   CX-07',88,K)
        a.rect(668,53,235,125,K)
        a.text(786,140,'04',74,Y,align='c')
        a.b(904,261,'組裝件',32,K,align='r')
        a.text(904,301,'ASSEMBLY',19,K,align='r')
def export():
    for i,(zh,en,key,spot) in enumerate(NAMES):
        for inv in range(2):
            color=[K,P][inv]
            suffix=['墨色','反白'][inv]
            a=Draw(240,240)
            mark(a,0,0,240,i,color)
            a.save('標誌/'+zh+'-徽記-'+suffix+'.svg',zh+' | '+key)
            a=Draw(544 if i==1 else 464,112)
            signature(a,6,6,100,i,color)
            a.save('標誌/'+zh+'-中英橫式-'+suffix+'.svg',zh+' | '+en)
    for i,zh in enumerate(SIGNS):
        a=Draw(960,360)
        sign(a,i)
        a.save(f'空間標識/{i+1:02}-{zh}.svg',zh)
    for key,zh,_ in ICONS:
        a=Draw(24,24)
        icon(a,0,0,24,key,'currentColor')
        a.save('介面/圖示/'+key+'.svg',zh+' | '+key)
    for i,s in enumerate(STATES):
        a=Draw(220,66)
        button(a,6,6,i)
        a.save(f'介面/按鈕/{i+1:02}-{s}.svg','開始校準 | '+s)
    a=Draw(480,480)
    target(a,240,240,210)
    a.save('介面/核心剖面.svg','核心對中示意圖')
    (ROOT/'介面/tokens.json').write_text(json.dumps(dict(colors=dict(ink=K,paper=P,signal=R,lab=C,heavy=Y,panel=SL,muted=M,border=G,pressed=FILL[2],hover=FILL[1]),
        font=dict(display='Dijing Display TC',body='Noto Sans TC'),icon=24,spacing=[4,8,12,16,24,32,48],button=dict(height=54,focus=2,offset=3,states=STATE_EN)),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':export()
