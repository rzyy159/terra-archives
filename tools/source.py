import os,sys,re,hashlib,html,time,json,pathlib,urllib.parse as p,urllib.request as u,concurrent.futures as cf,collections
sys.stdout.reconfigure(encoding='utf8')
Path=pathlib.Path
C=Path('cache'); B=Path('babel'); C.mkdir(exist_ok=True); B.mkdir(exist_ok=True)
links=json.loads(Path('src/catalog.json').read_text('utf8'))['items'][0]['links']
def get(path,url,timeout=26,silent=False):
 path=Path(path)
 if path.exists():return path.read_bytes()
 try:
  req=u.Request(url)
  with u.urlopen(req,timeout=timeout) as r:b=r.read()
  if len(b)<30:raise ValueError(len(b))
  path.parent.mkdir(exist_ok=True,parents=True)
  path.write_bytes(b)
  return b
 except Exception as e:
  if not silent:print(path,e,flush=True)
  return b''
def wiki(page,save=None):
 return get(C/(save or (page.replace('/','_')+'.html')),'https://prts.wiki/w/'+p.quote(page)).decode()
def media(n):
 n=n.replace(' ','_'); h=hashlib.md5(n.encode()).hexdigest()
 return 'https://media.prts.wiki/'+h[0]+'/'+h[:2]+'/'+p.quote(n)
def batch(f,a,k=4):
 with cf.ThreadPoolExecutor(k) as ex:return list(ex.map(f,a))
def stage(i):
 s=wiki(links[i][1],str(i)+'.html')
 if not s:return
 m=re.search(r'\[(?:HEADER|Dialog|Background|Blocker)(?:\(|\])',s,re.I)
 if not m:print('Missing',i);return
 script=html.unescape(s[m.start():s.find('</',m.start())]).strip()
 print(i,len(script),script[:45],script[-28:],flush=True)
 (C/(str(i)+'.txt')).write_text(script,'utf8')
 time.sleep(.35)
if __name__=='__main__':
 batch(stage,range(23))
 batch(wiki,['巴别塔','剧情资源概览','关卡一览/曲谱/回想/方舟'])
