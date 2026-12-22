"""在暫存區實體化通用繁中文字面，保留未改動的原始可變字型。"""
import hashlib, tempfile, os, fontTools
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT=Path(__file__).resolve().parents[1]
ORIGINAL=ROOT/'字型/NotoSansTC-VF.ttf'
DIGEST='864727d210d54f2537bbe23b3a839436c3992af72de9322af5270897246bd44f'
TARGET=ROOT/'字型/DijingDisplayTC-SemiBold.ttf'

def static():
    assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest()==DIGEST
    out=Path(tempfile.gettempdir())/f'dijing-{DIGEST}-560-{fontTools.version}.ttf'
    checkpoint='7f28953c7e0602828c1974b17358b34e2d1a4aacf83baf8d7d6f93fd42a709b3'
    if not out.is_file() or hashlib.sha256(out.read_bytes()).hexdigest()!=checkpoint:
        f=TTFont(ORIGINAL, recalcTimestamp=False)
        instantiateVariableFont(f,{'wght':560},inplace=True,optimize=False)
        tmp=out.with_suffix(f'.{os.getpid()}.tmp')
        f.save(tmp)
        tmp.replace(out)
    return out

if __name__=='__main__':
    print(static())
