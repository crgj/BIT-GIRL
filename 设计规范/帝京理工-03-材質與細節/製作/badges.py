"""Export all marks from the same curve and type masters used on page 2."""
import resvg_py
from vector import Draw,ROOT
from crest import official,horizontal,emblem,INK,SNOW,BLUE,FROST,NAME
def render(a,path,title,width):
    a.save(path+'.svg',title)
    ink=resvg_py.svg_to_bytes(svg_path=str(ROOT/(path+'.svg')),width=width)
    (ROOT/(path+'.png')).write_bytes(ink)
def generate():
    variants=[('正式',official,900,732),('橫式',horizontal,1408,304),('圖形',emblem,760,470)]
    for variant,fn,w,h in variants:
        for tone,ink,accent in [('墨色',INK,None),('反白',SNOW,None),('夜光',SNOW,FROST),('冰藍',INK,BLUE)]:
            a=Draw(w,h)
            fn(a,0,0,w,ink,accent)
            render(a,'校徽/'+variant+'-'+tone,NAME+' · '+variant+' · '+tone,1800)
    a=Draw(1440,760,INK)
    official(a,130,159,540,SNOW,FROST)
    a.rect(800,0,640,380,'#E7EBEF')
    horizontal(a,864,135,512,INK,BLUE)
    a.rect(800,380,320,380,'#F9FAFC')
    emblem(a,884,523,152,INK)
    a.rect(1120,380,320,380,'#202B37')
    emblem(a,1204,523,152,SNOW)
    render(a,'應用/校徽組合',NAME+' · 正式校徽組合',1440)
if __name__=='__main__':generate()
