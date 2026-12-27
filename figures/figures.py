"""Build the diagrams and empirical panels from the accompanying counts."""
from pathlib import Path
import csv,collections
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle,FancyArrowPatch
matplotlib.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'ps.fonttype':42})
INK='#132F40';BLUE='#1B5679';TEAL='#01695F';RUST='#A64518';GRAY='#49626E';FAINT='#EAF0F3';MINT='#E2F2EC';TAN='#FBEDE2';W='#FFFFFF';LINE='#BDCED2'
def read(s):
 return list(csv.DictReader(open('data/'+s+'.csv')))
def start(h):
 global fig,a
 fig=plt.figure(figsize=(450/72,h/72))
 a=fig.add_axes([0,0,1,1]);a.set_xlim(0,450);a.set_ylim(h,0);a.axis('off')
def save(s):fig.savefig(s+'.pdf',metadata={'Creator':'Matplotlib'});plt.close(fig)
def txt(x,y,s,f=8.6,c=INK,b=False,align='left'):
 return a.text(x,y,str(s),ha=align,va='center',fontsize=f,color=c,fontweight='bold' if b else 'normal')
def mid(x,y,s,f=8.6,c=INK,b=False):txt(x,y,s,f,c,b,'center')
def rect(x,y,w,h,c):a.add_patch(Rectangle((x,y),w,h,facecolor=c,edgecolor='none'))
def line(x,y,k,z,c=LINE,w=.65):a.plot([x,k],[y,z],lw=w,color=c,solid_capstyle='butt')
def arrow(x,y,k,z,c=GRAY):a.add_patch(FancyArrowPatch((x,y),(k,z),color=c,arrowstyle='-|>',mutation_scale=9,lw=1.1,shrinkA=0,shrinkB=0))
def story():
 start(162)
 txt(0,8,'A   What the project merged',9.3,INK,True)
 txt(0,29,'Main branch',8.4,GRAY,True);txt(0,64,'Repair branch',8.4,GRAY,True)
 line(85,29,432,29,GRAY,1)
 line(103,29,133,64,GRAY,1);line(133,64,322,64,GRAY,1);arrow(322,64,366,30)
 for x,y,t,c in [(103,29,'',GRAY),(195,29,'',TEAL),(300,64,'',RUST),(368,29,'',TEAL)]:
  a.scatter([x],[y],s=37,facecolors=c,edgecolors='white',lw=.8,zorder=5)
 rect(137,18,116,10,W)
 mid(195,22,'Statistics fix lands',8.3,TEAL,True)
 mid(194,40,'Mean = 10',8.4,TEAL)
 mid(244,56,'Primality edit',8.3,RUST,True)
 mid(301,75,'Head still gives 2.5',8.3,RUST)
 rect(331,14,114,13,W);mid(376,21,'Merge keeps both',8.3,TEAL,True)
 mid(378,41,'Mean = 10',8.4,TEAL)
 txt(0,94,'B   What the task asks the evaluator to apply',9.3,INK,True)
 for i,(label,blurb,col,bg) in enumerate([('Published base','Mean = 10',BLUE,FAINT),('Production + test edits','Both return to 2.5',RUST,TAN),('Distributed patch','84 of 84 pass',RUST,TAN)]):
  x=[0,143,319][i];w=[112,145,131][i];rect(x,109,w,46,bg)
  mid(x+w/2,123,label,8.5,col,True);mid(x+w/2,140,blurb,8.4,INK)
 arrow(115,132,139,132);arrow(291,132,315,132)
 save('origin')
def coverage():
 r=read('targets');n=collections.Counter(t['language'] for t in r);v=collections.Counter(t['language'] for t in r if t['seen']=='0')
 L={'ts':'TypeScript','js':'JavaScript','cpp':'C++','ocaml':'OCaml','php':'PHP'}
 start(154)
 txt(0,8,'Focal tasks by repository language',9.2,INK,True)
 rect(225,4,10,8,TEAL);txt(239,8,'Outside ChainSWE',8,TEAL)
 rect(334,4,10,8,'#9AB5C4');txt(348,8,'In a shared project',8,BLUE)
 for j in range(5):
  x=72+12.3*5*j;line(x,19,x,138,'#D4DFE3',.5);mid(x,146,j*5,7.4,GRAY)
 for i,(l,c) in enumerate(n.most_common()):
  y=25+13.3*i
  txt(0,y,L.get(l,l.capitalize()),8.25,INK)
  rect(72,y-3.9,c*12.3,7.8,'#9AB5C4');rect(72,y-3.9,v[l]*12.3,7.8,TEAL)
  txt(77+12.3*c,y,c,8.3,INK,True)
 line(380,22,380,136)
 for i,(label,value) in enumerate([('tasks',106),('projects',63),('languages',9)]):
  mid(415,33+i*40,value,13,TEAL,True);mid(415,46+i*40,label,8,GRAY)
 save('scope')
def compare():
 m=read('ablation');n=[('pyomo','Pyomo #2849'),('kinto','Kinto HTTP #138'),('openmdao','OpenMDAO #3190'),('python-babel','Babel #338'),('stac-utils','PySTAC #208'),('zh-lx','pinyin-pro #279'),('graph-gophers','GraphQL-Go #356'),('astropenguin','xarray-dataclasses #87'),('liampauling','flumine #200'),('core-gatech-group','serpentTools #273'),('dai-lab','Copulas #106')]
 start(234)
 txt(0,9,'Release and task',8.7,INK,True)
 for j,s in enumerate(['Distributed tests','PR-scoped tests']):
  mid(198+j*167,9,s,9,INK,True);line(117+j*167,17,279+j*167,17)
 for j,s in enumerate(['Published list','Rebuild','Published list','Rebuild']):
  mid(156+j*83.5,27,s,8,GRAY,True)
 palette={'Both':(FAINT,BLUE),'D only':(TAN,RUST),'U only':(MINT,TEAL),'Neither':('#F0F0F1','#4D4F51'),'No recovery':('#F7F3E4','#72551C')}
 for i,(prefix,label) in enumerate(n):
  y=49+i*16.5+(8 if i>=7 else 0)
  if i in [0,7]:txt(0,y-11,'V2.1' if not i else 'V2',7.8,BLUE,True);line(26,y-11,111,y-11)
  txt(0,y,label,7.85,INK)
  for j,(suite,rule) in enumerate([('stock','release'),('stock','rerun'),('trim','release'),('trim','rerun')]):
   v=next(x for x in m if x['task'].startswith(prefix+'__') and x['rep']=='0' and x['tests']==suite and x['policy']==rule)
   lab='No recovery' if v['F']=='0' and rule=='rerun' else {'00':'Neither','01':'U only','11':'Both','10':'D only'}[v['stock']+v['upstream']]
   bg,fg=palette[lab];midpt=156+j*83.5;rect(midpt-40,y-7.3,80,14.6,bg);mid(midpt,y,lab,8.2,fg,True)
 save('decisions')
def repair():
 start(121)
 for i,v in enumerate(['Published base','Distributed patch','PR-scoped patch']):
  x=[0,151,303][i];w=145
  rect(x,1,w,52,FAINT if not i else (TAN if i==1 else MINT))
  mid(x+w/2,13,v,8.6,[BLUE,RUST,TEAL][i],True)
  mid(x+w/2,29,['58 / 59','59 / 59','59 / 59'][i],11,INK,True)
  mid(x+w/2,43,['Slice test fails','Slice test passes','Slice test passes'][i],8.2,GRAY)
 mid(224,66,'Run the earlier bound test on all three programs',8.7,INK,True)
 for i,s in enumerate(['[2, 3]','UnboundLocalError','[2, 3]']):
  x=[0,151,303][i];w=145
  rect(x,79,w,37,TAN if i==1 else MINT)
  mid(x+w/2,90,s,8.6,RUST if i==1 else TEAL,True)
  mid(x+w/2,105,['Worked before the edit','Regression exposed','Both behaviors pass'][i],8,INK)
 save('pyomo')
def pipeline():
 start(143)
 for x,colour,bg,title,steps in [
 (0,BLUE,FAINT,'A    Paired search in V2',['Index edits in both directions','Require one earlier partner']),
 (232,BLUE,FAINT,'B    Single-task sample in V2.1',['Compare each task with its PR','Inspect changes outside the PR'])]:
  rect(x,0,218,41,bg)
  txt(x+8,8.7,title,9,colour,True)
  txt(x+8,21,steps[0],8.3);txt(x+8,32,steps[1],8.3)
  arrow(x+108,42,x+108,51,BLUE)
 rect(0,52,450,31,MINT);txt(8,61,'RQ1    Establish file history',9,TEAL,True)
 txt(8,74,'Check the base, branch head and merge on production and test paths.',8.35)
 arrow(108,84,108,94,TEAL)
 txt(117,89,'Selected paired tasks',7.6,GRAY)
 for x,title,one,two in [(0,'RQ2    Compare programs','Base, distributed, scoped, upstream','Score under the published rules'),(232,'RQ3    Vary the evaluation','Two test versions and two lists','Check agent edits with and without a reversal')]:
  rect(x,95,218,46,FAINT if not x else TAN)
  txt(x+8,105,title,8.95,BLUE if not x else RUST,True)
  txt(x+8,118,one,8.4);txt(x+8,130,two,8.25)
 arrow(219,117,231,117)
 save('plan')
story();coverage();compare();repair();pipeline()
