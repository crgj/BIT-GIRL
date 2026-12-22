# /// script
# requires-python = ">=3.11,<3.12"
# dependencies = [
# "fonttools==4.62.0","numpy==2.3.5","opencv-python==4.13.0.92","pillow==12.3.0",
# "reportlab==4.4.9","shapely==2.2.0","pypdf==6.21.4"
# ]
# ///
"""重建或只核對現有成品，再打包。從本專案保留的兩個底圖與第一版 TTF 開始。"""
import sys,hashlib,subprocess,zipfile,io,contextlib,re,json
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from pypdf import PdfReader
from base import ROOT
from verify import verify_font
sys.dont_write_bytecode=True
def run(*args):
    subprocess.run(args,cwd=ROOT,check=True)
def rebuild():
    from relay import build
    build()
    # 載入新字型後才產生 SVG、預覽和動效。
    from identity import export
    from glass import export_glass
    from motion import render
    from book import render_pdf
    export()
    export_glass()
    render()
    render_pdf()
def check():
    verify_font()
    from glass import PHRASES
    for path,n in [('單位識別',32),('裝備標識',7),('玻璃字標',18),('介面/圖示',20)]:
        files=list((ROOT/path).glob('*.svg'))
        assert len(files)==n
        for p in files:
            a=ET.parse(p).getroot()
            assert a.find('{*}title') is not None and 'viewBox' in a.attrib
            assert not {e.tag.split('}')[-1] for e in a.iter()} & {'text','image','script'}
    for tone in ('墨色','反白','夜光','冰藍'):
        assert (ROOT/f'單位識別/帝京理工大學-校徽-{tone}.svg').is_file()
    for _,_,unit in PHRASES:
        for suffix in ('反白','墨色','全幅定位'):
            assert (ROOT/'玻璃字標'/f'{unit}-{suffix}.svg').exists()
    for unit in ['DIT','L07','DHI','SOE']:
        for kind in ['校標','中英組合']:
            for shade in ['反白','墨色']:
                assert (ROOT/'單位識別'/f'{unit}-{kind}-{shade}.svg').exists()
    print('SVG  |  77 份，所有文字轉輪廓。含 6 組全幅與深淺底玻璃字標')
    archive=np.asarray(Image.open(ROOT/'依據/已確認-L07.png').convert('RGB'))
    output=np.asarray(Image.open(ROOT/'05-實驗室.png').convert('RGB'))
    assert archive.shape==output.shape==(1200,1800,3)
    diff=np.abs(archive.astype('int16')-output)
    print(f'PNG  |  確認圖與輸出逐像素 RGB 檢查，最大通道差 {diff.max()}，平均差 {diff.mean():.6f} / 255')
    if diff.max()>0:print('使用其他版本的光柵化工具時，以依據內已確認的 PNG 為準。')
    assert diff.mean()<.8
    pdf=PdfReader(ROOT/'帝京理工｜字體與標識 02.pdf')
    assert len(pdf.pages)==10
    for page in pdf.pages:assert page.extract_text().strip()
    print('PDF  |  10 頁，版面均有可檢索文字')
    for name,pattern in [('標識試排.html',r'(?:src|href)="([^"]+)"'),('介面/specimen.css',r'url\(([^)]+)\)')]:
        p=ROOT/name
        for href in re.findall(pattern,p.read_text(encoding='utf8')):
            assert (p.parent/href).exists(),href
    run('node','--check','介面/specimen.js')
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(ROOT/'動效/DIT-光纖接入.mp4')]))
    st=info['streams'][0]
    assert (int(st['nb_frames']),int(st['width']),int(st['height']),float(st['duration']))==(240,960,960,8.0)
    run('ffmpeg','-hide_banner','-loglevel','error','-xerror','-i','動效/DIT-光纖接入.mp4','-f','null','-')
    print('HTML |  本機字型、靜態資產與 JS 語法通過')
    print('MP4  |  960 × 960，8 秒，240 幀，FFmpeg 全段解碼通過')
def pack():
    out=io.StringIO()
    with contextlib.redirect_stdout(out):check()
    report=ROOT/'製作/驗證紀錄.txt'
    paths=sorted(p for p in ROOT.rglob('*') if p.is_file() and p!=report and
      p.suffix.lower() in {'.ttf','.html','.css','.js','.json','.png','.jpg','.svg','.txt','.py','.mp4','.md','.pdf'}
      and not any(s.startswith('.') for s in p.relative_to(ROOT).parts))
    report.write_text(out.getvalue()+'\nSHA-256\n'+''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT).as_posix()}\n' for p in paths),encoding='utf8')
    dest=ROOT.parent/'帝京理工-字體與標識-02.zip'
    tmp=dest.with_suffix('.part')
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for p in paths+[report]:z.write(p,p.relative_to(ROOT.parent).as_posix())
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None
        print(out.getvalue(),len(z.namelist()),'份檔案，ZIP 檢核通過')
    tmp.replace(dest)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('請勿停用驗證')
    if '--check-only' in sys.argv:check()
    else:
        if '--pack-only' not in sys.argv:rebuild()
        pack()
