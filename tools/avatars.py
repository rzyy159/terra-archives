from source import *
sys.path.insert(0,'cache/lib')
from PIL import Image
import io,shutil
D=C/'cn';S=D/'story';E=D/'excel';T=Path('terra')
def read(f):return json.loads(f.read_text('utf-8-sig'))
def dump(f,v):f.parent.mkdir(exist_ok=True,parents=True);f.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')),'utf8')
catalog=read(Path('src/catalog.json'))['items']
chars=read(E/'character_table.json')
hb=read(E/'handbook_info_table.json')['handbookDict']
roster={k:v['name'] for k,v in chars.items()if k in hb and k.startswith('char_')}
def avatar(k):
 n=roster[k];f=T/'avatars'/(k+'.webp')
 if f.exists():return True
 basename='头像_'+n+'.png'
 src=Path('people_work')/basename
 if not src.exists():src=C/'ava'/basename
 try:
  b=get(src,media(basename),timeout=20,silent=True)
  im=Image.open(io.BytesIO(b));im.thumbnail((196,196))
  f.parent.mkdir(exist_ok=True,parents=True);im.save(f,'WEBP',quality=91);return True
 except Exception:return False
 finally:time.sleep(.45)
def probe(path):
 try:
  a=u.urlopen('https://torappu.prts.wiki/assets/'+path,timeout=15)
  print(path,a.status,a.headers.get('Content-Length'),a.read(8),flush=True)
 except Exception as e:print(path,e,flush=True)
if __name__=='__main__':
 if '--probe' in sys.argv:
  batch(probe,['avg/images/49_i01.png','avg/image/49_i01.png','avg/illustrations/49_i01.png','avg/illustration/49_i01.png','avg/images/bg_0_babel.png','avg/background/bg_0_babel.png','charavatars/char_002_amiya.png','avg/characters/char_002_amiya_1.png'])
 print(len(roster),flush=True)
 for start in range(0,len(roster),50):
  a=batch(avatar,list(roster)[start:start+50]);print(start,sum(a),flush=True)

