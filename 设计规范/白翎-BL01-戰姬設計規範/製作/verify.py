"""Check the identity of the two masters and the dimensions used by the design plates."""
import hashlib
import json
from pathlib import Path
from struct import unpack

ROOT=Path(__file__).resolve().parents[1]
EXPECTED={
    '白模網格.png':'75afff8d3f77b6137238b484285b56efb9575aba99f6c660c5cd419162fc12a1',
    '彩色生成圖.png':'82b67635ac4ae3a65cbb8424b5634118239f6013aac4eb55f73665c22ffe9931'
}

def originals():
    for name,digest in EXPECTED.items():
        data=(ROOT/'原圖'/name).read_bytes()
        assert hashlib.sha256(data).hexdigest()==digest,name
        assert unpack('>II',data[16:24])==(1536,1024)
    print('BL-01 / 2 original PNGs, 1536 x 1024, original hashes verified.')

def measurements():
    source=(ROOT/'讀圖資料.js').read_text(encoding='utf-8')
    data=json.loads(source.split('=',1)[1].strip().rstrip(';'))
    front=data['wire'][0]
    assert 30<=front['top']<=33 and 251<=data['chin']<=255
    assert 864<=data['base']<=867 and 997<=front['bottom']<=1000
    assert abs(data['span']-3.76)<0.02
    assert len(data['swatches'])==5
    assert data['swatches'][0]['hex']=='#D1D0D9'
    assert data['swatches'][-1]['hex']=='#2C2B2C'
    print('Projected dimensions and reference swatches verified.')

if __name__=='__main__':
    originals()
    measurements()
