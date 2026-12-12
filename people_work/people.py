from raw import *
art=json.loads((D/'art.json').read_text('utf8'))
scenelines=[Path(f'cache/{i}.txt').read_text('utf8') for i in range(23)]
def clean(s):
 s=s.replace('Dr.{@nickname}','博士').replace('{@nickname}','博士').replace('\\n','\n')
 return re.sub(r'</>|<p=\d+>|<@[^>]+>','',s).strip()
def memory(s):
 lines=[]
 def add(s):
  if clean(s):lines.append(clean(s))
 count=1;switched=False
 for row in s.splitlines():
  row=row.strip().lstrip('\ufeff')
  if not row:continue
  if not row.startswith('['):
   add(row);continue
  command,_,text=row.partition(']')
  key=re.split('[ (=]',command[1:])[0].lower()
  params=dict(re.findall(r'(\w+)\s*=\s*"([^"]*)"',command))
  if key=='decision':
   opts=params['options'].split(';');count=len(opts);switched=False
   if count==1:add('博士　'+opts[0])
   else:add('【博士的选项】\n'+'\n'.join(f'{i}　{t}' for i,t in enumerate(opts,1)))
  elif key=='predicate' and count>1:
   ref=params.get('references','').split(';')
   if len(ref)<count:
    add('【选择 '+'、'.join(ref)+'】');switched=True
   elif switched:add('【共同剧情】');switched=False
  elif key in ('sticker','subtitle'):add(params.get('text',''))
  elif key=='name' or key=='multiline':
   if text:add(params.get('name','')+'　'+text)
  elif key=='animtext':add(text.replace('</><p=2>',' · '))
  elif text and re.search('[一-龥]',text):add(text)
 return '\n\n'.join(lines)
def archive(n):
 files=[];records=[];race=origin=''
 ids={'博士':['npc_001_doctor'],'W':[chars['W'],chars['维什戴尔']],'凯尔希':[chars['凯尔希'],'npc_003_kalts']}.get(n,[chars[n]] if n in chars else [])
 for char in ids:
  data=hb['handbookDict'][char]
  for i,item in enumerate(data['storyTextAudio']):
   title=item['storyTitle']
   if n=='W':title=('W' if char==ids[0] else '维什戴尔')+' · '+title
   if n=='阿米娅' and i<9 and i!=4:title=('术师与近卫' if i<4 else '医疗')+' · '+title
   if char=='npc_003_kalts':title='早期档案 · '+title
   content='\n\n'.join(k['storyText'] for k in item['stories'])
   if i==0:
    intro=dict(re.findall(r'【(.*?)】([^\n]*)',content))
    if not race:race=intro.get('种族','')
    if not origin:origin=intro.get('出身地','')
   files.append(dict(title=title,text=clean(content)))
  for grp in data['handbookAvgList']:
   for j,sub in enumerate(grp['avgList'],1):
    text=(D/(sub['storyTxt'].split('/')[-1]+'.txt')).read_text('utf8')
    title=grp['storySetName']
    if len(grp['avgList'])>1:title+=f' · {j}'
    records.append(dict(title=title,text=memory(text),intro=sub['storyIntro']))
 return files,records,race,origin
def build():
 out=[]
 for f in sorted(D.glob('people-*.txt')):
  for row in f.read_text('utf8').splitlines():
   if not row.strip():continue
   n,aka,role,group,race,origin,bio,events,relations,idx=row.strip().split('|')
   aliases=[a for a in aka.split(',') if a]
   files,records,rr,oo=archive(n)
   scenes=list(map(int,idx.split(','))) if idx else []
   source=n if n in chars or n in ['博士','血魔大君','特蕾西娅','特雷西斯','曼弗雷德'] else '剧情角色一览'
   entry=dict(name=n,aliases=aliases,role=role,group=group,race=race or rr,origin=origin or oo,bio=bio.split('~'),events=[{'date':k.split('/',1)[0],'text':k.split('/',1)[1]} for k in events.split('~')],relations=[{'name':k.split('/',1)[0],'text':k.split('/',1)[1]} for k in relations.split('~')],source='https://prts.wiki/w/'+p.quote(source),files=files,records=records,isOperator=n in chars,scenes=scenes,**art[n])
   if n=='W':entry['variant']=art['维什戴尔']
   assert n and entry['race'] and entry['origin'],n
   out.append(entry)
 for item in out:
  for rel in item['relations']:
   if not any(k['name']==rel['name'] for k in out):print('Missing:',item['name'],rel)
  print(item['name'],len(item['files']),[(i['title'],len(i['text'])) for i in item['records']])
 data=json.dumps(out,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
 (OUT/'people.js').write_text('window.PEOPLE = '+data+';\n',encoding='utf8')
 print(len(out),'profiles,',sum(x['isOperator'] for x in out),'operators,',sum(len(x['files']) for x in out),'files,',sum(len(x['records']) for x in out),'records')
if __name__=='__main__':build()
