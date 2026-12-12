from archive import *
r=read(E/'roguelike_topic_table.json')['details']
files={f.stem:f for f in(S/'obt/rogue').rglob('*.txt')}
seen=set()
def article(f):
 seen.add(f)
 s=files[f].read_text('utf-8-sig')
 if '[Dialog('in s:
  lines=[]
  for row in s.splitlines():
   if row.startswith('[Title]'):continue
   if row.startswith('['):
    cmd,_,row=row.partition(']');k=attrib(cmd).get('head')
    if k:row=chars.get(k,{}).get('name','')+'　'+row
   lines.append(row)
  s='\n'.join(lines)
 return gameplain(s)
tot=collections.Counter()
for n in range(7):
 g=r['rogue_'+str(n)]if n else read(E/'roguelike_table.json')
 a=[];i=n+32
 for k,v in g['endings'].items():
  text=v.get('desc')or v.get('description')
  if text:
   stage=next((j for j,link in enumerate(byid[i]['links'])if link[0]==v['name']),None)
   a.append(['结局档案',v['name'],text,stage])
 for v in ((g.get('archiveComp')or{}).get('endbook')or{}).get('endbook',{}).values():
  for item in v.get('clientEndbookItemDatas')or[]:
   k=item['endBookId']
   if k in files:
    a.append(['结局后记',v['title']+' · '+item['endbookName'],article(k),next((j for j,t in enumerate(byid[i]['links'])if t[0]==v['title']),None)])
 for k,w in (g.get('monthSquad')or{}).items():
  for sub in range(1,5):
   path=(w.get('chatId')or'')+'_'+str(sub)
   if path not in files:path=path.replace('month_chat_','month_record_')
   if path in files:a.append(['月度记录',(w['teamName']or'小队')+' · '+str(sub),article(path)])
 if n==3:
  for j in range(1,14):a.append(['挑战记录','记录 '+str(j).zfill(2),article('challenge_rogue_3_1_'+str(j))])
 for k,f in files.items():
  if k not in seen and f'rogue_{n}_'in k:
   a.append(['其他记录',k,article(k)])
 index={}
 for v in g['choiceScenes'].values():
  if not v.get('description') or not v.get('title'):continue
  text=gameplain(v['description'])
  if not re.search('[一-龥]',text):continue
  title=gameplain(v['title'])
  index.setdefault(title,{})[text]=1
 for k,texts in index.items():a.append(['探索事件',k,'\n\n'.join(texts)])
 js(T/'books'/f'extra{i}.js','window.EXTRA',a)
 tot.update(x[0]for x in a)
print(tot,len(seen))
for n in range(10,14):
 a=[]
 for f in sorted((S/'obt/record'/f'main_{n}').glob('*.txt')):
  s=f.read_text('utf-8-sig').strip()
  a.append(['行动记录','记录 '+f.stem.split('_')[-1],gameplain(s)])
 js(T/'books'/f'extra{n+2}.js','window.EXTRA',a)
