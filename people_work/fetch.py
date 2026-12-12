import re,html,hashlib,json,time,sys,urllib.request as u,urllib.parse as p,concurrent.futures as cf
from pathlib import Path
D=Path('people_work')
OUT=Path('babel/people')
def get(url,f,large=False):
 f=D/f
 if not f.exists():
  try:
   s=u.urlopen(url,timeout=35).read()
   f.write_bytes(s)
   print(f,len(s),flush=True)
  except Exception as ex:print(f,ex,flush=True);return None
 return f.read_bytes()
def page(n):
 d=get('https://prts.wiki/w/'+p.quote(n),n.replace('/','_')+'.html')
 return d.decode('utf8') if d else ''
def gamedata(n):
 for root in ['https://raw.githubusercontent.com/Kengxxiao/ArknightsGameData/master/zh_CN/gamedata/','https://raw.githubusercontent.com/yuanyan3060/ArknightsGameResource/main/gamedata/']:
  f=n.split('/')[-1]+'.json'
  d=get(root+n+'.json',f)
  if d:return json.loads(d)
def multi(fun,seq,n=4):
 with cf.ThreadPoolExecutor(n) as pool:return list(pool.map(fun,seq))
def media(n):
 s=n.replace(' ','_')
 h=hashlib.md5(s.encode()).hexdigest()
 return 'https://media.prts.wiki/'+h[0]+'/'+h[:2]+'/'+p.quote(s)
if __name__=='__main__':
 multi(gamedata,['excel/'+n for n in ['handbook_info_table','story_review_table','character_table']])
 multi(page,'巴别塔 特雷西斯 血魔大君 博士 特蕾西娅 曼弗雷德 角色一览 剧情角色一览 魔王 W 赫德雷 阿斯卡纶 伊内丝 阿米娅 凯尔希'.split())
