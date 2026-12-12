from video import *
from resources import render
for k in ('cg','actors','audio','bg','faces','extra'):
 log=C/('load_'+k+'.log')
 if not log.exists():continue
 todo=[s.partition(' ')[0]for s in log.read_text('utf8').splitlines()]
 def retry(name):
  u=read(C/'inventory.json')[k][name]
  return name,render(k,name,u)
 print(k,[q for q in batch(retry,todo,3) if q[1]!='ok'][:20],flush=True)
for path in ['video/act55side/tl02.mp4','video/act49side/ta02.mp4','video/act45side/ss01.mp4']:one(path)

