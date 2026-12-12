from textdata import *
from resources import cid
def js(f,var,data):
 f.parent.mkdir(parents=True,exist_ok=True)
 f.write_text(var+'='+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';\n','utf8')
def gameplain(s):
 return re.sub(r'<[^>]*>','',clean(s)).replace('{@nickname}','博士').replace('Dr.博士','博士')
def actor_key(n):return n.strip('“”').lower()
def index_cast():
 tally=collections.Counter()
 faces=collections.defaultdict(collections.Counter)
 appearance=collections.defaultdict(dict)
 for i in books:
  for j,s in enumerate(read(C/'stages'/f'{i}.json')):
   for l,(n,body,kind)in enumerate(s['lines']):
    if str(l)in s['changes']:f=s['changes'][str(l)]
    if not n or '？'in n or '&'in n:continue
    n=n.strip('“”')
    tally[n]+=1;appearance[n].setdefault(i,[j,l])
    ids=set(f[2].values());a=f[2].get(f[3])or(next(iter(ids))if len(ids)==1 else None)
    if a:
     faces[n][a.partition('#')[0]]+=1
 dump(C/'roles.json',dict(tally=tally,faces={n:[k for k,_ in v.most_common(4)]for n,v in faces.items()},appearance=appearance))
def filesfor(k):
 a=[];b=[];info={};bio=[]
 data=hb[k]
 for j,item in enumerate(data['storyTextAudio']):
  title=item['storyTitle'];t='\n\n'.join(gameplain(k['storyText'])for k in item['stories'])
  if not j:info=dict(re.findall(r'【(.*?)】([^\n]*)',t))
  if title=='客观履历'and not bio:bio=t.split('\n\n')
  if k=='char_002_amiya'and j<9 and j!=4:title=('术师与近卫'if j<4 else '医疗')+' · '+title
  a.append(dict(title=title,text=t))
 for g in data['handbookAvgList']:
  for j,sub in enumerate(g['avgList']):
   title=g['storySetName']+(' · '+str(j+1) if len(g['avgList'])>1 else '')
   t=parse(txt(sub['storyTxt']),True)
   if not t:print('EMPTY',k,title)
   b.append(dict(title=title,text=t,intro=sub.get('storyIntro','')))
 return info,bio,a,b
def operators():
 res={}
 for k,n in roster.items():
  info,bio,a,b=filesfor(k)
  res[n]=dict(k=k,race=info.get('种族',''),origin=info.get('出身地',''),bio=bio,fc=len(a),rc=len(b))
  js(T/'dossiers'/(k+'.js'),'window.RECORDS["'+k+'"]',[a,b])
 dump(C/'operators.json',res)
 print(len(res),sum(x['fc']for x in res.values()),sum(x['rc']for x in res.values()))
if __name__=='__main__':index_cast();operators()
