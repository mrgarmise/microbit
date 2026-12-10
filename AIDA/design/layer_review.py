"""Render representative actual A1 mini G-code paths with feature colors and mm axes."""
from collections import Counter
import json
import math
from pathlib import Path
import re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
PLATES=ROOT/'manufacturing/plates'
COLORS={'Outer wall':'#ae653b','Inner wall':'#c99b65','Bottom surface':'#829d6f',
        'Top surface':'#5f9d92','Bridge':'#a18bba','Support':'#77a9cc','Support interface':'#4488af'}
CHECKS=[
 ('05_cam',1,2.8,'Cam floor at Z 2.8 mm'),
 ('05_cam',1,5.2,'Captured groove at Z 5.2 mm'),
 ('06_drive',2,2.0,'84-tooth gear at Z 2.0 mm'),
 ('14_expired',1,3.8,'Stage IV facial shell at Z 3.8 mm'),
]

def layer_paths(path,target):
    layer=0
    feature='Custom'
    xy=[0.,0.]
    lines=[]
    commands=Counter()
    for source in path.open(errors='replace'):
        if source.startswith('; Z_HEIGHT:'):
            layer=float(source.split(':')[1])
            if layer>target+.001:
                break
        if source.startswith('; FEATURE:'):
            feature=source.split(':',1)[1].strip()
        body=source.split(';')[0].split()
        if not body or body[0] not in ('G0','G1','G2','G3'):
            continue
        p={v[0]:float(v[1:]) for v in body[1:]
           if re.fullmatch('[XYEIJ][-+]?([0-9]+([.][0-9]*)?|[.][0-9]+)',v)}
        before=xy
        xy=[p.get('X',xy[0]),p.get('Y',xy[1])]
        if abs(layer-target)>.001 or p.get('E',0)<=0 or before==xy:
            continue
        points=[before,xy]
        if body[0] in ('G2','G3') and 'I' in p and 'J' in p:
            center=np.asarray(before)+[p['I'],p['J']]
            start=math.atan2(before[1]-center[1],before[0]-center[0])
            end=math.atan2(xy[1]-center[1],xy[0]-center[0])
            sign=1 if body[0]=='G3' else -1
            sweep=(sign*(end-start))%(2*math.pi)
            a=start+sign*np.linspace(0,sweep,max(4,math.ceil(sweep/.02)))
            points=center+math.hypot(p['I'],p['J'])*np.column_stack((np.cos(a),np.sin(a)))
        lines.append((points,feature))
        commands[feature]+=1
    assert lines,path
    return lines,commands

def main():
    fig,axes=plt.subplots(2,2,figsize=(11,10),layout='constrained')
    results=[]
    for axes,(plate,index,z,title) in zip(axes.flat,CHECKS):
        paths,counts=layer_paths(PLATES/plate/f'plate_{index}.gcode',z)
        colors=[COLORS.get(k,'#aeb5a6') for _,k in paths]
        axes.add_collection(LineCollection([pts for pts,_ in paths],colors=colors,linewidths=.60))
        axes.set(xlim=(0,180),ylim=(0,180),title=title)
        axes.set_aspect('equal')
        axes.set_xticks([0,45,90,135,180]); axes.set_yticks([0,45,90,135,180])
        axes.grid(alpha=.15)
        results.append({'job':plate,'plate':index,'layer_z_mm':z,'deposition_move_count_by_feature':dict(counts)})
    fig.suptitle('AIDA D01 · observed extrusion toolpaths (bed mm)',fontsize=16)
    fig.savefig(ROOT/'verification'/'representative_sliced_layers.png',dpi=170)
    (ROOT/'verification'/'representative_sliced_layers.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':
    main()
