"""Reproduce the joint geometry and the calibrated sternum path, in mm."""
from pathlib import Path
import os,sys,json,importlib.util
import numpy as np
folder=Path(__file__).resolve().parents[1]
design=folder.parent/'地下核心组装车间'
out=folder/'assets'
def read_module(name,file):
    spec=importlib.util.spec_from_file_location(name,file)
    module=importlib.util.module_from_spec(spec)
    here=Path.cwd()
    try:
        spec.loader.exec_module(module)
    finally:
        os.chdir(here)
    return module
from solve_arm import solve
solve()
el=read_module('elbow',design/'05_肘部验证'/'elbow.py')
data={}
for k,s in el.parts.items():
    if 'tendon' in k:continue
    rotor=k in ('axle','cross_pin','grooved_output_arm')
    if rotor:s=el.turn(s,-45)
    vv,ff=s.val().tessellate(.15,.24)
    data[k]=[rotor,[round(c,4) for v in vv for c in v.toTuple()],[i for f in ff for i in f]]
(out/'elbow.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
print(len(data),'parts')
