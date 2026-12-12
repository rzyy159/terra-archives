from archive import *
from resources import face_extent
def picture(art):
 a=art.lower().removeprefix('avg_').removesuffix('.png')
 for k in ('cg/'+a,'bg/'+a.removeprefix('bg_'),'bg/'+a):
  if (T/(k+'.webp')).exists():return k+'.webp'
 return None
def sprite_map():
 asset=set(f.stem for f in (T/'actors').glob('*.webp'))
 figures={k.lower():v for k,v in read(C/'figs.json').items()}
 index={};sprites=[];names=[];encoded={}
 for k,fig in figures.items():
  if cid(fig[0])not in asset:
   fig=figures.get(k.partition('#')[0],fig)
   if cid(fig[0])not in asset:continue
  x=[cid(fig[0])]
  if len(fig)>1 and cid(fig[1])in asset:
   with Image.open(T/'actors'/(x[0]+'.webp'))as tex:
    x+=[cid(fig[1]),*fig[2:6],*face_extent(x[0],tex.size,fig[2:6])]
  if tuple(x)not in encoded:
   encoded[tuple(x)]=len(sprites);sprites.append(x);names.append(k)
  index[k]=encoded[tuple(x)]
 js(T/'portraits.js','window.FIGURES',sprites)
 dump(C/'figure-index.json',index)
 return index
def build():
 index=sprite_map()
 used={'bg':set(),'audio':set(),'cg':set(),'actors':set()}
 exists={k:{a.stem for a in (T/k).glob('*')}for k in used}
 missing=collections.Counter()
 for name in ('index.html','base.css','reader.css','OFL.txt','seal.svg','title.font','recap.js'):
  if name!='index.html':shutil.copyfile(B/name,T/name)
 for n in range(3):shutil.copyfile(B/f'audio/theme{n}.mp3',T/f'audio/theme{n}.mp3')
 for f in (B/'people').glob('*.webp'):
  (T/'people').mkdir(exist_ok=True);shutil.copyfile(f,T/'people'/f.name)
 allinfo={};counts=collections.Counter()
 for i in books:
  t=byid[i]
  stages=read(C/'stages'/f'{i}.json')
  gallery={};songs={};backs=[];total=0
  for j,s in enumerate(stages):
   if i==17 and j>=19:
    s=stages[j]=stage(i,j,books[i][j])
    if j in (19,20):s['title']='“她”';s['part']='接受' if j==19 else '拒绝'
    if j==21:s['part']='常规'
   raw=txt(books[i][j])
   vid=re.search(r'(?i)\[video\(res="(.*?)"',raw)
   if vid:
    video=vid[1].lower()
    assert (T/video).is_file(),video
    s['video']=video;counts['videos']+=1
    before=raw[:vid.start()]
    s['videoAt']=len(parse(before)['lines'])
    if not s['lines']:
     s['lines']=[['',s['code']+'　'+s['title'],'video']]
     s['changes']={'0':['bg_black','',{},'',None]}
   s['pictures']={k:min(v,len(s['lines'])-1)for k,v in s['pictures'].items()if k in exists['cg']}
   for k in s['pictures']:gallery.setdefault(k,s['code']+' · '+s['title'])
   freq=collections.Counter()
   for key,state in s['changes'].items():
    bg,cg,slots,focus,music=state
    if bg not in exists['bg']:missing['bg/'+bg]+=1;state[0]='bg_black'
    if cg and cg not in exists['cg']:missing['cg/'+cg]+=1;state[1]=''
    if state[0]not in ('bg_black','bg_white','black','white'):freq[state[0]]+=1
    for side,a in list(slots.items()):
     ind=index.get(a,index.get(a.partition('#')[0]))
     if ind is None:missing['actor/'+a]+=1;del slots[side]
     else:slots[side]=ind
    if music:
     if '/' in music[0]:music[0]=music[0].split('/')[-1]
     if music[0]not in exists['audio']:
      missing['song/'+music[0]]+=1;state[4]=None
     else:
      songs[music[0]]=1
      if music[1]not in exists['audio']:music[1]=''
   opts=list(s['pictures'])
   s['cover']=('cg/'+opts[0]+'.webp'if opts else 'bg/'+freq.most_common()[0][0]+'.webp'if freq else '')
   if s['cover']:backs.append(s['cover'])
   total+=sum(1 for n,b,k in s['lines']if k!='video')
   counts['intro']+=bool(s['intro']);counts['choices']+=len(s['choices']);counts['lines']+=len(s['lines']);counts['sections']+=1
  primary=picture(t['art'])or(backs[0]if backs else 'bg/bg_black.webp')
  banners=list(dict.fromkeys([primary]+['cg/'+k+'.webp'for k in gallery]+backs))[:4]
  if i==75:banners=['cg/'+k+'.webp' for k in ['49_i21_1','49_i07','49_i10_1','49_i17']]
  for j,s in enumerate(stages):s['cover']=s['cover']or primary
  volume={k:v for k,v in t.items()if k not in ['links','illustration','art']}
  js(T/'books'/f'{i}.js','window.STORY',dict(stages=stages,gallery=gallery,songs=list(songs),banners=banners,volume=volume))
  allinfo[i]=dict(name=t['name'],series=t['series'],category=t['cat'],year=t['year'],count=len(stages),rows=total,art=primary,imgs=len(gallery),music=len(songs),intro=sum(bool(s['intro'])for s in stages),video=sum('video'in s for s in stages))
 js(T/'directory.js','window.VOLUMES',allinfo)
 dump(C/'volumes.json',allinfo);dump(C/'missing.json',missing)
 print(counts,missing.most_common(12))
if __name__=='__main__':build()
