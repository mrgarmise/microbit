"""Generate dimensioned plan, side section and sampled cam plot."""
from pathlib import Path
from math import sin, cos, pi
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
import numpy as np
from parameters import *
ROOT=Path(__file__).resolve().parents[1]
fig,ax=plt.subplots(1,2,figsize=(12,6),layout='constrained')
for a in ax:
    a.set_aspect('equal')
    a.grid(alpha=.18)
    a.set_xlabel('mm')
    a.set_ylabel('mm')
for r,col,ls in [(147,'#2f827b','-'),(150,'#2f827b',':'),(85,'#806341','-'),(53.75,'#444','--')]:
    ax[0].add_patch(Circle((0,0),r,fill=False,color=col,linestyle=ls))
angles=np.linspace(0,360,721)
path=np.array([polar(FOLLOWER_R+lift(a),a) for a in angles])
ax[0].plot(path[:,0],path[:,1],color='#93532c',linewidth=2,label='Follower centerline')
ax[0].add_patch(Rectangle((-79,-79),158,158,fill=False,color='#717b7c',linestyle=':'))
for deg in (0,90,180,270):
    x,y=polar(133,deg)
    ax[0].text(x,y,f'{deg}°',ha='center',va='center',fontsize=9)
ax[0].set(xlim=(-163,163),ylim=(-163,163),title='A  ·  Plan, datum at mast center')
ax[0].annotate('',(-147,-161),(147,-161),arrowprops={'arrowstyle':'<->','color':'#293630'})
ax[0].text(0,-158,'294 ID reference',ha='center',fontsize=8)
ax[0].legend(loc='lower right',fontsize=8)
symbols=[(-20,9,40,102,'Mast'),(-85,72,170,10,'Captured cam at Z72–82'),
         (-53.75,49,107.5,8,'84T gear'),(-79,0,158,6,'Base deck'),
         (105,110,11,89,'Mask engaged'),(121,110,11,89,'Mask extended'),
         (-35,111,114,5,'Fixed eye/mouth bridge')]
for x,z,w,h,name in symbols:
    ax[1].add_patch(Rectangle((x,z),w,h,fill=False,linewidth=1.15,
                               edgecolor='#3d6259',linestyle='--' if 'extended' in name else '-'))
ax[1].add_patch(Circle((69,157),16,fill=False,color='#7c4e24'))
ax[1].add_patch(Rectangle((94,117),1.6,23,fill=False,color='#b03625'))
ax[1].axvline(147,color='#2c7e73')
ax[1].axvline(-147,color='#2c7e73')
ax[1].axhline(213,color='#2c7e73')
for label,xy,loc in [
  ('Ø32 globe\nZ157 axis',(69,160),(-40,184)),
  ('16 mm stroke',(121,181),(69,205)),
  ('Cover / lid Z213',(147,213),(20,229)),
  ('Stationary cam',(67,77),(4,101)),
  ('Pinion center Y−63.97',(-63.97,54),(-151,69)),
  ('Mouth port Z117–140',(94,127),(-47,143))]:
    ax[1].annotate(label,xy,loc,arrowprops={'arrowstyle':'->','color':'#3c554a'},fontsize=8)
ax[1].set(xlim=(-161,161),ylim=(-8,239),title='B  ·  Side section, audience at right')
fig.suptitle('AIDA D01  /  reference dimensions and motion envelopes',fontsize=15)
fig.savefig(ROOT/'assembly'/'dimensioned_views.pdf')
fig.savefig(ROOT/'assembly'/'dimensioned_views.png',dpi=156)
plt.close(fig)
a=np.linspace(0,90,901)
fig,ax=plt.subplots(figsize=(8,4),layout='constrained')
ax.plot(a,[lift(v) for v in a],label='Departing mask')
ax.plot(a,[lift(v-90) for v in a],label='Arriving mask')
ax.set(xlabel='Progress from seated index (degrees)',ylabel='Radial lift (mm)',xlim=(0,90),ylim=(-.2,16.5))
ax.legend(); ax.grid(alpha=.2)
fig.savefig(ROOT/'assembly'/'cam_motion_plot.png',dpi=165)
