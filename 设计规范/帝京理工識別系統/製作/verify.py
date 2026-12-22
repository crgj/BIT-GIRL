"""從實際落盤的成品驗收，不讀製字程式的中間值。"""
from pathlib import Path
import string, unicodedata as ud
from fontTools.ttLib import TTFont

BASE = Path(__file__).resolve().parents[1]

def big5():
    result = set()
    for a in range(0xa1,0xfa):
        for b in range(0x40,0xff):
            try:
                result.add(bytes((a,b)).decode('big5'))
            except UnicodeDecodeError:
                pass
    return result

def verify_face():
    from PIL import ImageFont
    p = BASE/'字型/DijingDisplayTC-SemiBold.ttf'
    face = TTFont(p)
    cmap = face.getBestCmap()
    repertoire = set(map(chr,cmap))
    need = big5()
    assert not need-repertoire, need-repertoire
    assert set(string.printable[:95]) <= repertoire
    assert len(repertoire)==20749 and len(need)==13706
    assert {face['hmtx'][cmap[ord(c)]][1] for c in string.punctuation}=={60},'符號邊界未統一'
    for c in string.ascii_letters+string.digits+string.punctuation+"帝京理工重實驗室":
        assert face['glyf'][cmap[ord(c)]].numberOfContours>0,c
    assert 'fvar' not in face and face['OS/2'].usWeightClass == 600
    raster = ImageFont.truetype(str(p),96)
    for group in ['O0o','1Il','Bb8','S5','Z2']:
        assert len(set(bytes(raster.getmask(c)) for c in group))==len(group)
    assert len({raster.getlength(n) for n in string.digits})==1
    for c in "帝京理工重實驗室":
        g=face['glyf'][cmap[ord(c)]]
        assert (g.xMin,g.xMax,g.yMin,g.yMax)==(35,1043,-75,835), c
        start=0
        for end in g.endPtsOfContours:
            seq=list(g.coordinates[start:end+1])
            assert all(a[0]==b[0] or a[1]==b[1] for a,b in zip(seq,seq[1:]+seq[:1])),c
            start=end+1
    im=raster.getmask('帝')
    line=[im[(im.size[1]-2)*im.size[0]+x]>128 for x in range(im.size[0])]
    assert sum(y and not x for x,y in zip([False]+line,line))==5
    print(f'TTF | {len(repertoire):,} Unicode 碼位 · {sum(ud.name(c,"").startswith("CJK UNIFIED IDEOGRAPH") for c in repertoire):,} 統一漢字 · Big5 {len(need):,} 字元覆蓋')
    print("字形 | 八字母版為正交輪廓，帝字五足齊底，數字等寬，易混英數字形相異")

def verify_assets():
    import xml.etree.ElementTree as E
    files=list(BASE.rglob("*.svg"))
    expected={f'標誌/{unit}-{kind}-{ink}.svg' for unit in ['帝京理工','帝京實驗室','帝京重工']
              for kind in ['中英橫式','徽記'] for ink in ['墨色','反白']}
    for folder,names in [('空間標識','材料實驗室 核心組裝廠 受限通道 設備銘牌 樓層索引 運輸箱噴印'),
                         ('介面/按鈕','預設 懸停 按下 焦點 載入 停用')]:
        expected.update(f'{folder}/{i:02}-{name}.svg' for i,name in enumerate(names.split(),1))
    icons='access alert check close core exit factory files flask grid lock pause play reset right scan signal temp tune unlock'
    expected.update(f'介面/圖示/{key}.svg' for key in icons.split())
    expected.add('介面/核心剖面.svg')
    actual={file.relative_to(BASE).as_posix() for file in files}
    assert actual==expected,actual^expected
    bottom=[r for r in E.parse(BASE/'標誌/帝京理工-徽記-墨色.svg').findall('{*}rect')
            if float(r.get('y'))+float(r.get('height'))==240]
    assert len(bottom)==5
    for file in files:
        tree=E.parse(file)
        assert tree.find('{*}title') is not None
        assert all(i.tag.split('}')[-1] not in ('text','image','script') for i in tree.iter())
    print(f'SVG | {len(files)} 份純向量資產')
def verify_docs():
    import re,json,hashlib
    from pypdf import PdfReader
    from PIL import Image
    doc=PdfReader(BASE/'帝京理工｜識別設計圖冊.pdf')
    assert len(doc.pages)==12
    assert len(doc.pages[-1].get('/Annots',[]))==11
    for page in doc.pages:
        assert page.extract_text().strip() and page.mediabox.width==1200
    for name in ['識別主視覺','標誌家族','重工廠房','控制台預覽','系統總覽']:
        with Image.open(BASE/(name+'.png')) as im:
            assert im.size==((1875,1475) if name=='系統總覽' else (1800,1200)),(name,im.size)
            if name=='系統總覽':
                assert im.getpixel((1045,965))[:3]==(128,227,221)
                assert im.getpixel((1045,1307))[:3]==(255,189,54)
    ui=BASE/'介面'
    html=(ui/'控制台.html').read_text(encoding='utf8')
    css=(ui/'console.css').read_text(encoding='utf8')
    js=(ui/'console.js').read_text(encoding='utf8')
    ids=set(re.findall(r'id="([^"]+)"',html))
    used=set(re.findall(r'\$\("([^"]+)"\)',js))
    assert not used-ids,used-ids
    for src in re.findall(r'(?:src|href)="([^"]+)"',html)+re.findall(r'url\("([^"]+)"\)',css):
        assert (ui/src).is_file(),src
    theme=json.loads((ui/'tokens.json').read_text(encoding='utf8'))
    assert all(value.lower() in css for value in theme['colors'].values())
    assert hashlib.sha256((BASE/'字型/OFL.txt').read_bytes()).hexdigest()=='1c05c68c34f9708415aada51f17e1b0092d2cea709bf4a94cd38114f9e73d7d9'
    print("文件 | 圖冊 12 頁，案例與字型連結 11 個，預覽 5 份。控制台資源、識別色與授權檔檢核通過")

def verify_all():
    verify_face()
    verify_assets()
    verify_docs()
if __name__=='__main__':verify_all()
