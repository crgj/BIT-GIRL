"""Refresh the open local monitor on actual Blender milestones during a batch."""
import time,re,locale
from progress import D,update
def count(name):
    return len(re.findall('Saved:',(D/'checks'/name).read_text('utf8',errors='ignore')))
last=-1
for _ in range(450):
    clips,stills=count('motion.log'),count('final.log')
    mark=(clips+stills)//5
    if mark!=last:
        preview='renders/正面试验.png|renders/侧面试验.png'
        if stills>=5:preview='renders/正面.png|renders/侧面.png'
        if stills>6:preview='renders/01_面甲.png'
        if stills>7:preview='renders/02_肌束.png'
        if stills>8:preview='renders/03_颈背.png'
        if stills>9:preview='renders/04_肩肘.png'
        if stills>10:preview='renders/05_骨盆.png'
        if stills==12:preview='renders/06_手腕.png'
        update(5,f'实际渲染进度　动作 {clips} / 48 帧　静帧 {stills} / 12 张',preview)
        last=mark
    if clips>=48 and stills>=12:break
    time.sleep(2)
