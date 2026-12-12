"""Compile additional reading material from the local CN story and Excel snapshot."""
from archive import *
def doc(path):
 return json.JSONDecoder().raw_decode(path.read_text('utf8').split('=',1)[1].strip())[0]
def plain(t):
 return re.sub(r'<[^>\n]{0,85}>','',clean(t or '')).replace('Dr.{@nickname}','博士').replace('{@nickname}','博士').strip()
def natural(s):return [int(x)if x.isdigit()else x for x in re.split(r'(\d+)',s)]
def groups():
 return collections.defaultdict(list)
dest=groups()
notes=groups()
used=set()
def add(i,typ,title,text,source=None):
 text=plain(text)
 title=plain(title).replace('\n',' ')[:94]
 if not title:title='记录 '+str(len(dest[i])+1)
 if not text or not re.search('[一-龥]',text):return
 key=(i,typ,title,text)
 if key in used:return
 used.add(key)
 dest[i].append([typ,title,text,None,source] if source else [typ,title,text])
 if source:notes['paths'].append(source)
a=read(E/'activity_table.json')
acts={v['id']:i for i,d in byid.items() if (v:=named.get(d['name']))}
acts.update({x.split('/')[1]:i for i,paths in books.items()for x in paths if x.startswith('activities/')})
acts.update({'act38d1':22,'act42d0':22,'act1lock':23,'act1sandbox':39,'act17d7':26})
meta=read(E/'story_review_meta_table.json')['actArchiveResData']
for k,v in meta['stories'].items():
 add(acts[k.split('_')[0]],'工作记录',((v.get('date')or'')+' · '+(v.get('desc')or'')).strip(' ·') or k,v['text'])
for k,v in meta['news'].items():
 add(acts[k.split('_')[0]],'报刊',v['newsFormat']['typeName']+' · '+v['desc'],v['newsText'])
for k,v in meta['landmarks'].items():
 add(acts[k.split('_')[0]],'调查物件',v['landmarkName'],v['landmarkDesc'])
for k,v in meta['logs'].items():
 add(acts[k.split('_')[0]],'调查日志','记录 '+k.split('_')[-1]+' · '+v['logDesc'][:19]+'…',v['logDesc'])
sir=a['siracusaData'];cards=sir['charCardMap']
for v in cards.values():add(63,'人物卡',v['charCardName'],v['charCardTitle']+'\n\n'+v['charCardDesc'])
for k,v in sir['operaInfoMap'].items():
 reviews=[c for c in sir['operaCommentInfoMap'].values()if c['referenceOperaId']==k]
 add(63,'剧评',v['operaName'],'\n\n'.join(c['commentTitle']+'　/　'+c['score']+'\n'+c['commentContent']for c in reviews))
for v in sir['pointDataMap'].values():add(63,'城市地标',v['pointName'],v.get('pointDesc'))
titles={v['textId'].lower():v['titleName']for v in meta['challengeBooks'].values()if v.get('textId')}
for k,v in sir['avgTaskMap'].items():
 task=sir['taskInfoMap'][k];ring=sir['taskRingMap'][task['taskRingId']]
 card=cards.get(ring.get('charCardId'),{}).get('charCardName','街头见闻')
 loc=sir['pointDataMap'].get(task['placeId'],{}).get('pointName','')
 titles[v['taskAvg'].lower()]=card+' · '+str(ring['sortIndex'])+'-'+str(task['sortIndex'])+'　'+loc
for v in a['anniv7thData']['clueData'].values():add(18,'七周年线索',v['clueOwner']+' · '+v['clueName'],v['clueDesc'])
five=a['fifthAnnivExploreData']
for v in five['exploreEventData'].values():
 texts=[v['desc']]
 for q in v.get('choiceIds') or []:
  w=five['exploreChoiceData'][q]
  texts.append('\n'.join([w['name'],w.get('desc')or '',*[(label+'　'+w[z])for z,label in [('successDesc','成功'),('failureDesc','失利')] if w.get(z)]]))
 add(16,'战区探索',v['typeName']+' · '+v['name'],'\n\n'.join(texts))
add(16,'战区广播','战区广播','\n\n'.join(v['content']for v in five['broadcastData'].values()))
words=read(E/'charword_table.json')['charExtraWords']
for v in a['missionArchives']['mission_archive_main_14']['nodes']:
 rows=[]
 for c in v['clips']:
  k=c['charId'];w=words[k+'_'+c['voiceId']]
  rows.append(chars.get(k,{}).get('name','')+'　'+w['voiceText'])
 add(16,'留声记录',v['title'],'\n'.join(rows))
sb=read(E/'sandbox_perm_table.json')['detail']
sbs=[next(iter(read(E/'sandbox_table.json')['sandboxActTables'].values())),sb['SANDBOX_V2']['sandbox_1'],sb['SANDBOX_V3']['sandbox_2']]
for i,g in enumerate(sbs,39):
 for v in (g.get('questLineData')or{}).values():
  if isinstance(v,dict):add(i,'任务故事',v.get('questLineTitle','任务'),v.get('questLineDesc'))
 events=groups()
 for v in (g.get('eventSceneData')or{}).values():
  if v.get('title')and v.get('desc'):events[v['title']].append(v['desc'])
 for n,rows in events.items():add(i,'荒野事件',n,'\n\n'.join(dict.fromkeys(rows)))
for j in range(7):
 g=read(E/'roguelike_table.json') if not j else None
 if j==1:topics=read(E/'roguelike_topic_table.json')['details']
 if j:g=topics['rogue_'+str(j)]
 for k,v in (g.get('items')or{}).items():
  if not v.get('description')or not v.get('name'):continue
  add(32+j,'藏品故事'if 'relic'in k.lower()else'物品志',v['name'],v['description'])
 for k,v in (g.get('failEndings')or{}).items():
  if isinstance(v,dict):add(32+j,'探索终止',v.get('name')or'未竟的旅途',v.get('desc')or v.get('description'))
 for k,v in (g.get('stages')or{}).items():
  if isinstance(v,dict)and v.get('name'):add(32+j,'关卡见闻',v['name'],v.get('description'))
# Preserve the placement of old entries. Do not rewrite the mapped story/ending IDs.
def locate(x):
 folder=x.split('/')[1];base=Path(x).name
 if folder=='sandboxperm':return 41 if 'sandbox_2' in x else 40
 if folder=='roguelike':return 32+int(x.split('/')[2][-1])
 if folder=='guide':
  if 'sandbox_perm/'in x:return 41 if 'sandbox_2'in x or 'sandbox_v3'in x else 40
  if 'crisis' in x or 'recalrune'in x:return 22
  m=re.match('l([0-9]+)-',x.split('/')[2])
  if m:return int(m[1])+2
  if x.split('/')[2]in ['beg','shop','bd','train','equip','stage','misc']:return 2
 if folder=='tutorial':
  if '/training/' in x or base.startswith(('tr_','tr-')):return 2
  m=re.match('main_(\\d+)-',base)
  if m:return int(m[1])+2
  if 'guide' in base:return 2
 if folder in acts:return acts[folder]
 return 21
idmap={k.split('_')[-1]:v for k,v in roster.items()}
idmap.update(closure='可露希尔',sys='PRTS',cshost='剧团长',doctor='博士',amiya='阿米娅',kalts='凯尔希')
faces=collections.defaultdict(set)
for name,(bio,pics)in read(C/'prts-roles.json').items():
 for pic in pics:
  key=pic.lower().removeprefix('avg_').split('$')[0].split('-')[0].removesuffix('.png')
  faces[key].add(name)
def speaker(k):
 k=k.lower().replace('$avatar_','').removeprefix('avg_')
 if k in chars:return chars[k]['name']
 if k in idmap:return idmap[k]
 if k.startswith('npc_'):k='avg_'+k
 if len(faces[k])==1:return next(iter(faces[k]))
 if k.startswith('char_') and k.rsplit('_',1)[0]in chars:return chars[k.rsplit('_',1)[0]]['name']
 return ''
controls='name popupdialog dialog tutorial narration voicewithin title decision multiline sticker animtext subtitle spellsticker avatarid isavatarright'.split()
def extract(raw):
 text=[];header='';names=[]
 for r in re.sub(r'\\[ \t]*\r?\n\s*','',raw).splitlines():
  r=r.strip()
  if not r or r.startswith(('//','---')):continue
  name=''
  if r.startswith('['):
   tag,_,r=r.partition(']')
   op=re.split('[=( ]',tag[1:].strip().lower())[0]
   if op=='header':header=plain(r);continue
   if op not in controls:continue
   args=attrib(tag)
   if op in ('name','multiline'):name=args.get('name','').strip()
   elif op=='decision':r=args.get('options','').replace(';','　/　');name='选项'
   elif op in ('sticker','subtitle'):r=args.get('text',r)
   else:
    name=speaker(args.get('dialoghead')or args.get('head')or args.get('avatarid')or'')
    if op=='dialog'and not name:name={'ask':'询问','self':'甲','other':'乙','answer':'回答'}.get(args.get('style'),'')
  if not plain(r):continue
  if name and name not in names and name not in ['PRTS','甲','乙','？？？','选项','询问','回答']:names.append(name)
  text.append(((name+'　')if name else '')+plain(r))
 return '\n'.join(text),header,names
base={x for l in books.values()for x in l}
sources=[x.relative_to(S).as_posix()[:-4]for x in S.rglob('*.txt')if '[uc]'not in str(x)]
unassigned=[];nums=collections.Counter()
for x in sorted(sources,key=natural):
 if x in base or x.startswith(('obt/rogue/','obt/record/','obt/memory/')):continue
 raw=txt(x);file=x.split('/')[-1]
 if file=='avg_segment_report'or file.startswith(('ref_','tmp_test')):notes['control'].append(x);continue
 text,header,names=extract(raw)
 if not re.search('[一-龥]',text):
  notes['video'if '[video('in raw.lower()else'empty'].append(x);continue
 i=locate(x)
 prefix=a['basicInfo'].get(x.split('/')[1],{}).get('name','')
 kind='活动对话'
 if '/beg/'in x:kind='序章补遗'
 elif '/shop/'in x:kind='采购中心'
 elif '/task/'in x:kind='街头任务'
 elif '/mark/'in x:kind='调查手记'
 elif '/chat_'in x:kind='调查访谈'
 elif '/battleavg/'in x or '/level/'in x:kind='关卡对白'
 elif 'training'in x or 'guide'in x or 'tutorial'in x:kind='引导对白'
 if i==21 and prefix:kind=prefix
 if i in [39,40,41]and kind=='关卡对白':kind=('支线对话'if 'branch'in file else'旅途对话')
 nums[i,kind]+=1
 n=str(nums[i,kind]).zfill(2)
 m=re.search('main_(\\d+)-(\\d+)',file)
 topic=('、'.join(names[:3])if names else '')or header
 if not re.search('[一-龥]',topic):topic=''
 if m:topic=str(int(m[1]))+'-'+str(int(m[2]))+'　'+topic
 brief=text.split('\n')[0].split('　')[-1].strip()
 label=n+'　'+(topic[:26]+' · ' if topic else '')+brief[:20]+('…'if len(brief)>20 else'')
 if '/beg/1b_'in x:label='隐藏剧情 · 再次回到指挥现场'
 if '/beg/1a_'in x:label='初次引导 · 继续前进'
 if '/shop/0_'in x:label='采购中心 · 可露希尔的介绍'
 if '/chat_'in x:label='访谈 '+n+' · '+brief[:25]
 if x.lower() in titles:label=titles[x.lower()]
 elif kind=='街头任务' and x.lower()[:-1]+'1' in titles:label=titles[x.lower()[:-1]+'1']+' · '+file.split('_')[-1]
 add(i,kind,label,text,x)
out={}
for i in books:
 prev=T/f'books/extra{i}.js'
 old=doc(prev)if prev.exists()else []
 rows=old+dest[i]
 if not rows:continue
 js(T/f'books/extended{i}.js','window.EXTRA',rows)
 out[i]=len(rows)
js(T/'appendices.js','window.APPENDICES',out)
dump(C/'supplement-audit.json',dict(counts=out,**notes))
print('source',len(sources),'books',len(out),'entries',sum(out.values()),'new',sum(len(v)for v in dest.values()),'path breakdown',[(n,len(v))for n,v in notes.items()])
print(collections.Counter(r[0]for v in dest.values() for r in v).most_common(30))

