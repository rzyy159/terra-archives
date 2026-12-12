from assets import *
from PIL import Image
from bs4 import BeautifulSoup
import shutil
def encode(src,dest,quality=91):
 if dest.exists():return
 dest.parent.mkdir(exist_ok=True,parents=True)
 im=Image.open(src)
 im.save(dest,'WEBP',quality=quality,method=4)
def package():
 jobs=[(f,B/'cg'/(f.stem+'.webp'),94) for f in (C/'cg').glob('*.png')]
 jobs+=[(f,B/'bg'/(f.stem+'.webp'),85) for f in (C/'avg/background').glob('*.png')]
 jobs+=[(C/f'avg/characters/{k}.png',B/'actors'/f'{ix}.webp',93) for k,ix in ids.items()]
 batch(lambda job:encode(*job),jobs,4)
 (B/'audio').mkdir(exist_ok=True)
 for k in musics:
  shutil.copyfile(C/audio(k),B/'audio'/(k[1:]+'.mp3'))
 for i in range(3):shutil.copyfile(C/('theme%d.mp3'%i),B/'audio'/('theme%d.mp3'%i))
ids={k:i for i,k in enumerate(sorted({n for s in sprites for n in character(s)[:2]}))}
def fig(n):
 data=character(n)
 a=[ids[data[0]]]
 if len(data)>1:
  w,h=Image.open(C/f'avg/characters/{data[0]}.png').size
  r=data[2]
  a.extend([ids[data[1]],r['x'],r['y'],r['w'],r['h'],w,h])
 return a
def attrs(cmd):
 return {k.lower():s or n.strip() for k,s,n in re.findall(r'(\w+)\s*=\s*(?:"([^"]*)"|([^,\)]+))',cmd)}
def append(rows,name,text,style=''):
 text=text.replace('\\n','\n').strip()
 if not text:return
 rows.append([name,text,style])
def parse(ix,s):
 rows=[];changes={};music=None;prev=None;bg='bg_black';cg=''; focus=''; slots={};appear={};fg={};grid='';cut={}
 for line in s.splitlines():
  line=line.strip()
  if not line:continue
  action,sep,txt=line[1:].partition(']')
  op=re.split('[=(]',action,1)[0].lower()
  a=attrs(action)
  if not line.startswith('['):append(rows,'',line)
  elif op in ('name','multiline'):append(rows,a['name'],txt)
  elif op in ('sticker','subtitle') and 'text' in a:append(rows,'',a['text'],'caption')
  elif op=='decision':append(rows,'博士',a['options'],'response')
  elif op in ('background','gridbg'):
   if op=='background':
    bg=a.get('image','bg_black').lower()
    assert bg in backgrounds,bg
   else:
    grid=a.get('imagegroup','').split('/')[0].lower()
   continue
  elif op=='image':
   cg=a.get('image','').lower()
   if cg:appear[cg]=min(len(rows),appear.get(cg,99999))
   continue
  elif op=='charslot':
   slot=a.get('slot','')[:1]
   if not slot:
    slots={};focus=''
   else:
    if 'name' in a:
     if a['name']=='char_empty':slots.pop(slot,None)
     else:slots[slot]=sprites.index(a['name'])
     if not 'focus' in a:focus=''
    if 'focus' in a:focus=a['focus'][:1]
    if a.get('ato','') in ('0','0.0') or a.get('alpha','')=='0':slots.pop(slot,None)
   continue
  elif op=='charactercutin':
   slot={'1':'l','2':'r','3':'m'}.get(a['widgetid'],'m')
   if a.get('name') and a['name'] in sprites:cut[slot]=sprites.index(a['name'])
   else:cut.pop(slot,None)
   continue
  elif op=='playmusic':
   music=[a['key'][1:],a.get('intro','')[1:]]
   continue
  elif op=='stopmusic':
   music=None;continue
  else:continue
  state=[grid or bg,cg,dict(cut or slots) if not cg else {},focus,music]
  if state!=prev:
   changes[len(rows)-1]=state
   prev=state
  name=rows[-1][0]
  if name and name!='？？？':
   x=state[2]
   if focus in x or len(x)==1:
    sprite=x.get(focus,next(iter(x.values())))
    fg.setdefault(name,collections.Counter())[sprites[sprite].split('#')[0]]+=1
 name=links[ix][0].split()
 return dict(code=name[0],title=name[1],part=name[2] if len(name)>2 else '幕间',url='https://prts.wiki/w/'+links[ix][1],lines=rows,changes=changes,pictures=appear),fg
def build():
 infos=[];counts={};totals=collections.Counter()
 for i,s in enumerate(scripts):
  assert s==(C/f'{i}.txt').read_text('utf8').strip()
  scene,fg=parse(i,s)
  infos.append(scene)
  for k,c in fg.items():counts.setdefault(k,collections.Counter()).update(c)
  totals.update(r[0] for r in scene['lines'])
  assert all('[' not in r[1] for r in scene['lines'])
  expected=sum(1 for l in s.splitlines() if l.strip() and (not l.startswith('[') or l.lower().startswith(('[name=','[multiline(','[decision(')) or l.lower().startswith(('[sticker(','[subtitle(')) and re.search(r'\btext\s*=',l,re.I)))
  if len(scene['lines'])!=expected:print('CHECK',i,len(scene['lines']),expected)
  print(i,len(scene['lines']),len(scene['changes']),len(scene['pictures']),end=' / ')
 print('\nTotal',sum(totals.values()),'lines',len(totals)-1,'speakers',sum(len(row[1]) for e in infos for row in e['lines']))
 db=BeautifulSoup((C/'关卡一览_曲谱_回想_方舟.html').read_text('utf8'),'html.parser')
 labels={k[4:]:a['name'] for node in db.select('.ssline-recollection-data') if node.find_previous('h2').text=='巴别塔' for a in json.loads(node.text)['items'] for k in a['cgs']}
 labels.update({'49_i03_2':'风暴之中','avg_5_7_shining':'雪原','32_i07':'王庭'})
 pics={k:labels[k] for x in infos for k in x['pictures']}
 data={'stages':infos,'sprites':[fig(k) for k in sprites],'spriteNames':sprites,'gallery':pics,'songs':[m[1:] for m in musics if m.endswith('loop')]}
 (C/'speakers.json').write_text(json.dumps({k:dict(counts.get(k,{})) for k,c in totals.most_common()},ensure_ascii=False,indent=1),'utf8')
 (B/'story.js').write_text('window.STORY='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';','utf8')
if __name__=='__main__':
 build()
 if '--package' in sys.argv:package()
