# /// script
# requires-python = ">=3.11,<3.12"
# dependencies = [
#   "fonttools==4.62.0", "shapely==2.2.0", "pillow==12.3.0",
#   "reportlab==4.4.9", "pypdf==6.21.4"
# ]
# ///
"""依相依順序重建、驗收及封裝識別系統。"""
import hashlib, sys, shutil, subprocess, io, zipfile, contextlib, os
from pathlib import Path
sys.dont_write_bytecode=True
from base import ROOT

def checksum(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def release():
    if not __debug__:raise RuntimeError("驗證模式不可加 -O")
    for tool in ['pdftoppm','node']:
        if not shutil.which(tool):raise FileNotFoundError(tool)
    from lettering import make
    make()
    # 在字型寫入後才載入向量引擎，以免排版時仍引用舊輪廓。
    from assets import export
    from book import book
    from overview import overview
    from verify import verify_all
    export()
    book()
    overview()
    subprocess.run(['node','--check',str(ROOT/'介面/console.js')],check=True)
    notes=io.StringIO()
    with contextlib.redirect_stdout(notes):
        verify_all()
    print(notes.getvalue())
    evidence=ROOT/'製作/驗證紀錄.txt'
    deliverables=sorted(p for p in ROOT.rglob('*') if p.is_file() and p!=evidence
         and p.suffix.lower() in {'.ttf','.txt','.py','.md','.pdf','.png','.html','.css','.js','.json','.svg'}
         and '__pycache__' not in p.parts and not any(x.startswith('.') for x in p.relative_to(ROOT).parts))
    evidence.write_text(notes.getvalue()+'JavaScript | node --check 通過\n\nSHA-256\n'+''.join(
        f'{checksum(p)}  {p.relative_to(ROOT).as_posix()}\n' for p in deliverables),encoding='utf-8')
    dest=ROOT.parent/'帝京理工-完整設計包.zip'
    temp=dest.with_suffix(f'.{os.getpid()}.tmp')
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for p in [*deliverables,evidence]:
            z.write(p,p.relative_to(ROOT.parent).as_posix())
    with zipfile.ZipFile(temp) as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(deliverables)+1
        print('ZIP |',len(z.namelist()),'份檔案，CRC 通過')
    temp.replace(dest)
    print(dest.name,checksum(dest))
if __name__=='__main__':release()
