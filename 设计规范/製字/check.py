"""核對輸出的八字字型、SVG 與封面參考，記錄渲染結果。"""
import json
from xml.etree import ElementTree as ET

import cv2
from fontTools.ttLib import TTFont
import numpy as np
from PIL import ImageFont
from shapely import Polygon, box, contains_xy, GeometryCollection

from measure import BASE, ROI, analyze
from typeface import CHARS, GLYPHS, WORDS, ADV, W, H, GAP, EM, BASELINE, OUT, width

SEMIBOLD_FONT = OUT / 'LGRebootStudy-SemiBold.ttf'
FACES = {
    'Regular': (1380,75,400,'-標準'),
    'SemiBold': (1540,50,600,''),
    'Black': (1480,40,900,'-特黑'),
}
if not __debug__:
    raise RuntimeError('請移除 -O 或 PYTHONOPTIMIZE，避免略過字型驗收。')

EXPECTED = {'重':[1,4], '啟':[3,1], '帝':[3,1], '京':[5,1],
            '理':[2,4], '工':[1,0], '戰':[5,6], '姬':[2,3]}


def compare(data, masks):
    """以字組中心和共同高度對齊，不逐字平移。取樣點為原圖像素中心。"""
    left, right = data['primary']['boxes_xywh']
    cx = (left[0] + right[0] + right[2])/2
    cy = left[1]+left[3]/2
    u = left[3]/H
    x0, y0, x1, y1 = ROI
    yy, xx = np.mgrid[y0:y1, x0:x1]+.5
    x = (xx-cx)/u + width('重启')/2
    y = (yy-cy)/u + H/2
    scores = {}
    for i, c in enumerate('重启'):
        sample = contains_xy(GLYPHS[c], x-i*ADV, y)
        obs = masks[i]
        scores[c] = round(float((sample & obs).sum()/(sample | obs).sum()), 5)
    return scores


def inspect_title(ch, rings, weight):
    """檢查輸出輪廓，包含末段回到起點的邊。"""
    outline = GeometryCollection()
    diagonals = 0
    for points in rings:
        for p,q in zip(points, points[1:] + points[:1]):
            assert p != q, (ch, '零長邊', p)
            diagonals += int(p[0] != q[0] and p[1] != q[1])
        outline = outline.symmetric_difference(Polygon(points))
    assert not diagonals, (ch, '斜邊數', diagonals)
    w, step, thickness, stem, middle, inset = {
        'Regular': (1230,200,100,100,100,200),
        'SemiBold': (1440,200,120,135,140,220),
        'Black': (1400,220,160,180,180,240)
    }[weight]
    if ch in '帝京':
        for y in (0,step,2*step):
            assert outline.covers(box(0,y,w,y+thickness)), (ch,'通欄橫畫缺失',y)
        assert not outline.intersection(box(0,thickness,w,step)).area, (ch,'頂橫留白')
        assert outline.covers(box((w-middle)/2,700,(w+middle)/2,1300)), (ch,'中豎位置')
    if ch == '帝':
        for x in (0,inset,w-inset-stem,w-stem):
            assert outline.covers(box(x,800,x+stem,1300)), ('帝',x,'豎畫未落底')
    if weight == 'SemiBold':
        if ch == '京':
            assert not outline.intersection(box(135,520,1305,640)).area
        if ch == '帝':
            assert outline.intersection(box(0,1000,1440,1100)).area == (4*135+140)*100
        if ch == '工':
            assert outline.covers(box(0,1135,1440,1300)) and outline.covers(box(630,0,810,1300))
    if weight == 'Black' and ch == '工':
        assert outline.covers(box(0,1080,1400,1300)), '工字底橫不足'
        assert outline.covers(box(580,0,820,1300)), '工字中豎不足'
    return {'edges':sum(map(len,rings)), 'diagonal_edges':diagonals,
            'ink_fraction': round(outline.area/(w*1300),4)}


def verify_files(weight):
    # 從匯出的 SVG 與 TTF 讀回向量，檢查排版寬度及每個輪廓的一致性。
    ft = TTFont(OUT/f'LGRebootStudy-{weight}.ttf')
    advance,offset,weight_class,tag=FACES[weight]
    four = weight != 'Regular'
    title = {}
    m = ft.getBestCmap()
    assert set(m) == set(map(ord, '帝京理工' if four else '重啟理工戰姬帝京'))
    assert ft['OS/2'].usWeightClass == weight_class
    assert ft['head'].unitsPerEm == 1380
    for word in (('帝京','帝京理工') if four else WORDS):
        suffix = tag if word.startswith('帝') else ''
        svg = ET.parse(OUT/f'{word}{suffix}.svg').getroot()
        paths = svg.findall('{http://www.w3.org/2000/svg}path')
        assert len(paths) == len(word)
        assert svg.get('viewBox') == f'0 0 {advance*len(word)-offset*2} 1300'
        for i, (ch, path) in enumerate(zip(word, paths)):
            glyph = m[ord(ch)]
            assert path.get('id') == glyph
            assert path.get('transform') == f'translate({i*advance} 0)'
            assert ft['hmtx'][glyph] == (advance, offset)
            g = ft['glyf'][glyph]
            assert (g.xMin, g.yMin, g.xMax, g.yMax) == (offset, -140, advance-offset, 1160)
            xy, ends, _ = g.getCoordinates(ft['glyf'])
            assert all(flag & 1 for flag in g.flags)
            coords = [(x-offset, BASELINE-y) for x, y in xy]
            rings = path.get('d').strip(' Z').split(' Z ')
            assert len(rings) == len(ends)
            decoded = []
            start = 0
            for ring, last in zip(rings, ends):
                points = [tuple(map(int, p.split())) for p in ring[1:].split(' L')]
                assert points == coords[start:last+1]
                decoded.append(points)
                start = last+1
            if ch in '帝京理工':
                title[ch] = inspect_title(ch, decoded, weight)
    ft.close()
    return title


def raster_check(weight):
    # 以約 48 px 及更大的字面試排，檢查連通區與封閉內白數。
    result = {}
    for size in (51, 69, 138):
        face = ImageFont.truetype(str(OUT/f'LGRebootStudy-{weight}.ttf'), size)
        status = {}
        for c in (CHARS if weight == 'Regular' else '帝京理工'):
            mask = face.getmask(c, mode='L')
            pixels = np.array(mask, dtype=np.uint8).reshape(mask.size[::-1])
            binary = np.pad((pixels >= 128).astype(np.uint8), 1)
            shapes = cv2.connectedComponents(binary)[0]-1
            holes = cv2.connectedComponents(1-binary, connectivity=4)[0]-2
            status[c] = [shapes, holes]
            assert status[c] == EXPECTED[c], (size, c, status[c])
        result[size] = status
    return result


def verify():
    data, masks = analyze()
    for weight in ('SemiBold','Regular','Black'):
        advance, offset = FACES[weight][:2]
        data[weight] = dict(geometry=verify_files(weight), components_holes_by_ppem=raster_check(weight),
                            dimensions_U=dict(width=(advance-offset*2)/100, height=H,
                                              gap=offset/50, advance=advance/100, upm=EM))
    data['overlap_iou'] = compare(data, masks)
    data['ink_fraction'] = {c: round(s.area/(W*H), 4) for c, s in GLYPHS.items()}
    (BASE/'量測與校驗.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n',
                                    encoding='utf-8')
    return data


if __name__ == '__main__':
    d = verify()
    for key in ('overlap_iou','ink_fraction','SemiBold'):
        print(key, d[key])
