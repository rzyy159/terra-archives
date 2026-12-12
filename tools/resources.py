from books import *
from PIL import ImageOps
import threading,subprocess,imageio_ffmpeg
v=read(S/'story_variables.json')
actors={k.lower():c for k,c in read(C/'avg/character.json').items()}
def cid(k):return hashlib.sha1(k.encode()).hexdigest()[:14]
def face_extent(key,size,rect):
 # The authoring canvas is the native texture, not the in-game placement size.
 # These two small creatures were exported at half resolution.
 W,H=size
 if key in {'aa451c377d685b','fa0fd84ab21bc7'} and (W,H)==(512,512):
  W,H=1024,1024
 x,y,w,h=rect
 if not (0<=x<x+w<=W and 0<=y<y+h<=H):
  raise ValueError(f'Invalid face rectangle on {key}: {rect} vs {W}x{H}')
 return W,H
def fig(name):
 k,_,exp=name.lower().partition('#');c=actors.get(k)
 if not c or not c['array']:return None
 a=next((x for x in c['array'] if str(x['name']).lower()in (exp,k+'_'+exp,k[:-1]+exp) or str(x.get('alias')or'').lower()==exp and exp),None)
 if not a and exp.isdigit():a=next((x for x in c['array']if x.get('index')==int(exp)-1),None)
 if not a:a=c['array'][0]
 if a.get('image'):return [a['image']]
 g=c['groups'][a['group']];rect=g['faceRect']
 # Resolve image dimensions in sprite_map once the texture is present.
 return [g['base'],a['face'],rect['x'],rect['y'],rect['w'],rect['h']]
def song(key):
 src=v.get(key.lstrip('$'))
 return src.lower().replace('sound_beta_2','audio').replace('#','__')+'.mp3' if isinstance(src,str) else ''
def inventory():
 paths={k:{} for k in ['cg','bg','audio','actors','faces','extra']}
 names={}
 missing=set()
 def asset(group,k):
  if not k:return
  key=k.lower()
  if group=='cg':url='avg/images/'+key+'.png'
  if group=='bg':url='avg/background/'+key+'.png'
  if group=='audio':
   url=song(k)
   if not url:missing.add(k);return
   key=key.lstrip('$')
  if group in ('actors','faces','extra'):
   url='avg/characters/'+k+'.png'
   key=cid(k)
  paths[group].setdefault(key,url)
 def collect(s):
  for op,command in re.findall(r'(?im)^\s*\[(character|charslot|charactercutin|playmusic|background|image|gridbg|verticalbg|largebg)\s*\(([^\n]*)',s):
   op=op.lower()
   for k,name in re.findall(r'(\w+)\s*=\s*"([^"]+)"',command):
    k=k.lower()
    if k in ('name','name2')and op in ('character','charslot','charactercutin'):
     if name in names:continue
     f=fig(name)
     if not f:missing.add(name);continue
     main=name.lower().partition('#')[0]
     if main not in names:names[main]=fig(main);asset('actors',names[main][0])
     names[name]=f
     if len(f)>1:asset('actors',f[0]);asset('faces',f[1])
     elif f[0]!=names[main][0]:asset('extra',f[0])
    elif k=='image':asset('cg' if op=='image' else 'bg',name)
    elif k=='imagegroup':
     for j in name.split('/'):asset('bg',j)
    elif k in ('intro','key')and op=='playmusic':asset('audio',name)
 for i in order:
  art=byid[i]['art'].lower().removeprefix('avg_').removesuffix('.png')
  if byid[i]['art'].lower().startswith('avg_'):asset('bg' if art.startswith('bg_') else 'cg',art.removeprefix('bg_')if art.startswith('bg_')else art)
  for f in books[i]:collect(txt(f))
 dump(C/'inventory.json',paths);dump(C/'figs.json',names);dump(C/'unknown.json',sorted(missing))
 print({k:len(a)for k,a in paths.items()},len(missing),flush=True)
def pathfor(group,k):
 return T/('actors' if group in ('extra','faces') else group)/(k+('.mp3' if group=='audio' else '.webp'))
def render(g,k,path):
 out=pathfor(g,k)
 if out.exists():return 'ok'
 a=C/path
 if g=='cg' and (C/'cg'/(k+'.png')).exists():a=C/'cg'/(k+'.png')
 try:
  if a.exists():b=a.read_bytes()
  else:
   with u.urlopen('https://torappu.prts.wiki/assets/'+p.quote(path),timeout=32)as r1:b=r1.read()
   time.sleep(.12)
  out.parent.mkdir(exist_ok=True,parents=True)
  if g=='audio':
   if not (b[:3]==b'ID3'or b[0]==255):return 'bad'
   r1=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-i','pipe:0','-ac','2','-ar','44100','-b:a','80k','-f','mp3','pipe:1'],input=b,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=0x08000000)
   if len(r1.stdout)<400:return 'bad'
   out.write_bytes(r1.stdout)
  else:
   im=Image.open(io.BytesIO(b))
   size={'cg':1344,'bg':1000,'actors':720,'extra':720,'faces':300}[g]
   if g not in ('actors','extra','faces'):im.thumbnail((size,size),Image.Resampling.LANCZOS)
   if g in ('bg','cg') and im.mode!='RGB':im=im.convert('RGB')
   im.save(out,format='WEBP',quality={'cg':84,'bg':76,'actors':96,'extra':96,'faces':96}[g],method=3)
  return 'ok'
 except Exception as e:return str(e)
def fetch(groups,workers=5):
 inv=read(C/'inventory.json')
 for g in groups:
  todo=[(g,k,path)for k,path in inv[g].items() if not pathfor(g,k).exists()]
  log=C/('load_'+g+'.log')
  with cf.ThreadPoolExecutor(workers)as ex,log.open('w',encoding='utf8')as fp:
   ct=0
   for j,status in enumerate(ex.map(lambda x:render(*x),todo)):
    ct+=status=='ok'
    if status!='ok':print(todo[j][1],status,file=fp,flush=True)
    if j%100==0 or j==len(todo)-1:print(g,j+1,len(todo),ct,flush=True)
if __name__=='__main__':
 if 'scan'in sys.argv:inventory()
 else:fetch(sys.argv[2:],int(sys.argv[1]))

