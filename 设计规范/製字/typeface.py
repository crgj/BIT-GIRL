"""以 U 為單位的字形母版。外框左上角為 (0, 0)，向右、向下為正。"""
from pathlib import Path
from dataclasses import dataclass
from shapely import LineString, box, union_all, get_parts
from shapely.affinity import scale
from shapely.geometry.polygon import orient
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

OUT = Path(__file__).resolve().parent.parent / '字樣'
W, H, GAP, T = 12.3, 13, 1.5, 1
ADV = W + GAP
SCALE = 100
EM = round(ADV * SCALE)
BASELINE = 1160
VERSION = '1.3'
BLACK_W, BLACK_GAP = 14, .8
BLACK_ADV = BLACK_W + BLACK_GAP
TITLES = ('帝京', '帝京理工')
WORDS = ('重啟', '帝京理工', '理工戰姬', '帝京')
CHARS = ''.join(dict.fromkeys(''.join(WORDS)))


def bar(y, left=0, right=W):
    return box(left, y, right, y+T)


def stem(x, top=0, bottom=H):
    return box(x, top, x+T, bottom)


def frame(left, top, right, bottom):
    return box(left, top, right, bottom).difference(
        box(left+T, top+T, right-T, bottom-T))


def stroke(*points):
    return LineString(points).buffer(T/2, cap_style='flat', join_style='mitre')


def draw():
    axis = (W-T)/2
    # 沿用原帖「启」的兩道通欄橫畫。第三道由冖、口各自的頂邊補足。
    cap = [bar(0), bar(2)]
    shapes = {
        '重': [*(bar(y) for y in range(0, 13, 2)), stem(axis),
              stem(0, 4, 9), stem(W-T, 4, 9)],
        '启': [*cap, stem(0, 2), stem(W-T, 2, 6),
              bar(5, 2), frame(2, 7, W, 13)],
        # 繁體戶部以頂橫連接長豎，將口框收在左側。
        '啟': [bar(0, 0, 5.8), stem(0), bar(2, 0, 5.8), stem(4.8, 2, 6),
              bar(5, 2, 5.8), frame(2, 7, 5.8, H),
              stroke((8, 0), (8, 4.4), (7.1, 5.3)), bar(2, 8),
              stroke((11.2, 2), (11.2, 8.35), (7.1, 12.45)),
              stroke((8, 6.4), (8, 8.5), (11.95, 12.45))],
        '帝': [*cap, stem(2, 2, 5), stem(W-3, 2, 5),
              bar(4), stem(0, 4), stem(W-T, 4),
              stem(axis, 6), bar(7, 2, W-2), stem(2, 7), stem(W-3, 7),
              bar(12, axis+2, W-2)],
        '京': [*cap, frame(0, 4, W, 8),
              stem(axis, 7), bar(12, 2, axis+T),
              bar(9, 0, axis-1), stem(0, 9),
              bar(9, axis+2), stem(W-T, 9)],
        # 里部從「重」的田部取形，拉開橫畫間隔。
        '理': [*(bar(y, 0, 3.6) for y in (0, 6, 12)), stem(1.3),
              frame(4.6, 0, W, 7), bar(3, 4.6), stem(7.95),
              bar(9, 4.6), bar(12, 4.6)],
        '工': [bar(0), stem(axis), bar(12)],
        # 戈的交叉處與女部末端保留斜線，沿法線方向量寬。
        '戰': [frame(0, 0, 3, 3), frame(4, 0, 7, 3),
              frame(0, 4, 7, 9), stem(3, 4), bar(6, 0, 7), bar(10, 0, 7),
              bar(3, 8), bar(0, 10.7),
              stroke((8.8, 0), (8.8, 9.15), (11.8, 12.15), (11.8, 10)),
              stroke((11.8, 5.5), (11.8, 8), (8.1, 11.7))],
        '姬': [bar(3, 0, 4.8),
              stroke((1.5, 0), (1.5, 8), (4.4, 10.9)),
              stroke((4.3, 3), (4.3, 7.8), (.36, 11.74)),
              stem(5.8), bar(0, 5.8), bar(12, 5.8),
              frame(7.8, 3.5, W, 9.5), stem(9.55, 0, 4), stem(9.55, 9)]
    }
    # 同一套外輪廓供 SVG、字型和 PDF 使用。鉤的尖端在字面邊界截齊。
    return {c: union_all(parts).intersection(box(0, 0, W, H)).simplify(1e-7)
            for c, parts in shapes.items()}


GLYPHS = draw()


def draw_black():
    """特黑母版另排筆畫與內白。座標先在百分之一 U 的整數格上合併。"""
    def horizontal(y, x=0, end=1400, thickness=160):
        return box(x,y,end,y+thickness)

    def vertical(x, y=0, end=1300, thickness=180):
        return box(x,y,x+thickness,end)

    crown = [horizontal(y) for y in (0,220,440)]
    shapes = {
        '帝': [*crown, vertical(240,220,600), vertical(980,220,600),
              vertical(0,440), vertical(1220,440), vertical(610,660),
              horizontal(780,240,1160), vertical(240,780), vertical(980,780),
              horizontal(1140,850,1160)],
        '京': [*crown, vertical(0,440,840), vertical(1220,440,840), horizontal(680),
              vertical(610,680), horizontal(1120,240,790,180),
              horizontal(900,0,550), horizontal(900,850), vertical(0,900), vertical(1220,900)],
        '理': [horizontal(0,0,420), horizontal(570,0,420), horizontal(1120,0,420,180),
              vertical(115,0,1300,190), vertical(480,0,760), vertical(1220,0,760),
              vertical(850), *(horizontal(y,480) for y in (0,300,600,860)),
              horizontal(1120,480,1400,180)],
        '工': [horizontal(0,thickness=180), vertical(580,thickness=240),
              horizontal(1080,thickness=220)]
    }
    return {c:scale(union_all(parts).simplify(0), 1/SCALE, 1/SCALE, origin=(0,0))
            for c, parts in shapes.items()}


BLACK = draw_black()


def draw_semibold():
    """主標版的橫豎與反白空間獨立定標，保留外框、巾部和中豎的共同底線。"""
    def horizontal(y, x=0, end=1440, thickness=120):
        return box(x,y,end,y+thickness)

    def vertical(x, y=0, end=1300, thickness=135):
        return box(x,y,x+thickness,end)

    crown = [horizontal(y) for y in (0,200,400)]
    shapes = {
        '帝': [*crown, vertical(220,200,520), vertical(1085,200,520),
              vertical(0,400), vertical(1305,400), vertical(650,605,1300,140),
              horizontal(740,220,1220), vertical(220,740), vertical(1085,740),
              horizontal(1165,875,1220,135)],
        '京': [*crown, vertical(0,400,760), vertical(1305,400,760), horizontal(640),
              vertical(650,640,1300,140), horizontal(1165,220,790,135),
              horizontal(870,0,565), horizontal(870,875), vertical(0,870), vertical(1305,870)],
        '理': [horizontal(0,0,420), horizontal(590,0,420), horizontal(1165,0,420,135),
              vertical(140,0,1300,140), vertical(505,0,760), vertical(1305,0,760),
              vertical(905), *(horizontal(y,505) for y in (0,320,640,902)),
              horizontal(1165,505,1440,135)],
        '工': [horizontal(0,thickness=135), vertical(630,thickness=180),
              horizontal(1135,thickness=165)]
    }
    return {c:scale(union_all(parts).simplify(0),1/SCALE,1/SCALE,origin=(0,0))
            for c,parts in shapes.items()}


@dataclass(frozen=True)
class Face:
    name: str
    label: str
    weight_class: int
    glyphs: dict
    advance: float
    gap: float

    def span(self, word):
        return len(word)*self.advance - self.gap


REGULAR = Face('Regular', '標準', 400, GLYPHS, ADV, GAP)
DISPLAY = Face('SemiBold', '中黑', 600, draw_semibold(), 15.4, 1)
ULTRA = Face('Black', '特黑', 900, BLACK, BLACK_ADV, BLACK_GAP)


def contours(shape):
    for polygon in get_parts(shape):
        p = orient(polygon, sign=1)
        for ring in (p.exterior, *p.interiors):
            yield list(ring.coords)[:-1]


def width(word):
    return REGULAR.span(word)


def commands(shape):
    return ' '.join('M' + ' L'.join(f'{round(x*SCALE)} {round(y*SCALE)}'
                                    for x, y in ring) + ' Z' for ring in contours(shape))


def svg(word, face):
    letters = face.glyphs
    advance = round(face.advance*SCALE)
    w = round(face.span(word)*SCALE)
    variant = face.label
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="1300" viewBox="0 0 {w} 1300">',
             f'<title>{word} · {variant} / {VERSION}</title>']
    for i, ch in enumerate(word):
        lines.append(f'<path id="uni{ord(ch):04X}" fill="#141617" fill-rule="evenodd" transform="translate({i*advance} 0)" d="{commands(letters[ch])}"/>')
    return '\n'.join(lines+['</svg>'])


def template():
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-75 -40 1380 1380" width="1380" height="1380">',
             '<title>字面 1230 × 1300 · 100 單位一格 · 隱藏 guides 再匯出</title>',
             '<g id="guides" fill="none" stroke-width="2">']
    for v in range(0, 1300, 200):
        lines.append(f'<rect x="0" y="{v}" width="1230" height="100" fill="#edf2f7"/>')
    for v in range(100, 1300, 100):
        lines.append(f'<path stroke="#d5dee7" d="M0 {v}h1230 M{v} 0v1300"/>')
    lines += ['<rect x="0" y="0" width="1230" height="1300" stroke="#194fbc"/>',
              '<path d="M615 0v1300 M0 650h1230" stroke="#e25422" stroke-dasharray="12 8"/>',
              '</g><g id="glyph" fill="#101318"></g></svg>']
    return '\n'.join(lines)


def make_font(path, face):
    chars, letters = (CHARS if face is REGULAR else '帝京理工'), face.glyphs
    advance = round(face.advance*SCALE)
    offset = round(face.gap*SCALE/2)
    cmap = {ord(c): f'uni{ord(c):04X}' for c in chars}
    outlines = {'.notdef': frame(1, 1, W-1, H-1)}
    outlines.update({cmap[ord(c)]: letters[c] for c in chars})
    font = FontBuilder(EM, isTTF=True)
    font.setupGlyphOrder(list(outlines))
    font.setupCharacterMap(cmap)
    glyphs, metrics = {}, {}
    for name, shape in outlines.items():
        pen = TTGlyphPen(None)
        for poly in contours(shape):
            points = [(round(x*SCALE)+offset, BASELINE-round(y*SCALE)) for x, y in poly]
            pen.moveTo(points[0])
            for pt in points[1:]:
                pen.lineTo(pt)
            pen.closePath()
        glyphs[name] = pen.glyph()
        metrics[name] = (advance, round(shape.bounds[0]*SCALE)+offset)
    font.setupGlyf(glyphs)
    font.setupHorizontalMetrics(metrics)
    font.setupHorizontalHeader(ascent=1200, descent=-180)
    family = 'LG Reboot Study'
    weight = face.name
    postscript = 'LGRebootStudy-'+weight
    revision = f'{float(VERSION):.3f}'
    font.setupNameTable(dict(familyName=family if face is REGULAR else family+' '+weight, styleName='Regular',
                             typographicFamily=family, typographicSubfamily=weight,
                             uniqueFontIdentifier=f'{postscript}-{revision}',
                             fullName=family+' '+weight, psName=postscript,
                             version='Version '+revision, description='Traditional Chinese display lettering for internal proofing.'))
    font.setupOS2(sTypoAscender=1200, sTypoDescender=-180, sTypoLineGap=0,
                  usWinAscent=1200, usWinDescent=180, fsSelection=0x40,
                  usWeightClass=face.weight_class, sxHeight=650, sCapHeight=BASELINE)
    font.setupPost()
    font.font.recalcTimestamp = False
    font.font['head'].fontRevision = float(VERSION)
    font.font['head'].created = font.font['head'].modified = 3880656000
    font.save(path)


def export():
    OUT.mkdir(exist_ok=True)
    for face in (REGULAR, DISPLAY, ULTRA):
        for word in (WORDS if face is REGULAR else TITLES):
            suffix = '-'+face.label if word in TITLES and face is not DISPLAY else ''
            (OUT / f'{word}{suffix}.svg').write_text(svg(word,face), encoding='utf-8')
        make_font(OUT / f'LGRebootStudy-{face.name}.ttf',face)
    (OUT / '造字網格.svg').write_text(template(), encoding='utf-8')


if __name__ == '__main__':
    export()
