"""Run after profiles.py. Join by known identities or verified sprite plus matching name."""
from archive import *
def doc(f):return json.JSONDecoder().raw_decode((T/f).read_text('utf8').split('=',1)[1].strip())[0]
ppl=doc('profiles.js')
pp={p['name']:p for p in ppl}
stat=read(C/'roles.json')
pr=read(C/'prts-roles.json')
codes=read(C/'figure-index.json')
def norm(pic):return pic.lower().removeprefix('avg_').split('$')[0].split('-')[0].removesuffix('.png')
def normn(x):return x.strip('“”')
from collections import defaultdict
picnames=defaultdict(set)
for n,(b,l) in pr.items():
 for pic in l:picnames[norm(pic)].add(n)

def rev():return {**{a:p for p in pp.values()for a in p['aliases']},**pp}
def merge(p,n):
 if n==p['name']or n in roster.values():return
 q=pp.get(n)
 if q and (q['relations']or q['events']or len(q['bio'])>1 or q.get('isOperator')):return
 if q:
  pp.pop(n)
  p['aliases']+=q['aliases']
  p['roles']={**q['roles'],**p['roles']}
  p['milestones']+=q['milestones']
  if p.get('fig')is None:p['fig']=q.get('fig')
  p['appear']+=q['appear']
 p['aliases']=list(dict.fromkeys(p['aliases']+[n]))
def fresh(n):
 return dict(name=n,aliases=[],role='剧情人物',group='剧情人物',source='https://prts.wiki/w/剧情角色一览',isOperator=False,appear=[],bio=[],roles={},events=[],milestones=[],relations=[])
for alias,n in [('雅儿','耶拉'),('教宗','伊万杰利斯塔十一世'),('杜小姐','杜遥夜'),('宁小姐','宁辞秋'),('瑟奇亚克','塑料骑士'),('发言人马克维茨','马克维茨'),('发言人恰尔内','恰尔内')]:
 if n in pp:merge(pp[n],alias)
manual={'汉密尔顿':'汉密尔顿上校','维斯利·威灵顿':'威灵顿公爵','肖恩·高多汀':'高多汀公爵','安费丽丝·温德米尔':'温德米尔公爵','勒内·莱托':'莱托中校','斯特凡诺·托雷格罗萨':'修道院主教','丹布朗·莱奥帕尔迪':'洗车工','法布里齐奥·威尼斯':'老威尼斯','郑清钺':'郑掌柜','慎楼':'老船夫','尚冢':'挑山人','炎礼':'真龙','麦基':'发言人麦基','“校官”':'校官','列维·克里奇科':'列维','“桥夹”克里夫':'桥夹”克里夫'}
omitted=[];wiki=0;used=set()
for raw,(bio,pics)in pr.items():
 n=re.sub(r'(?<=[\u3400-\u9fff]) +(?=[\u3400-\u9fff])','',raw)
 if not bio.strip() or '占位符'in n:omitted.append(raw);continue
 keys=[norm(x)for x in pics if norm(x) in codes]
 matches=[a for a,faces in stat['faces'].items() if len(a)>=2 and a!=n and (a in n or n in a) and faces[0] in keys and len(picnames[faces[0]])==1]
 if n in manual:matches.insert(0,manual[n])
 if n in ['“母亲”','盾卫中的一员']:matches=[]
 r=rev()
 p=r.get(n)or next((r[a]for a in matches if a in r),None)
 if not p:
  if not keys and n not in stat['appearance']and not matches:omitted.append(raw);continue
  pp[n]=p=fresh(n)
 if p['name']in used or p.get('isOperator'):continue
 used.add(p['name'])
 for a in [n,*matches]:
  if a not in r or r[a]is p or (a in pp and not pp[a].get('isOperator')):merge(p,a)
 if p.get('fig')is None and keys:p['fig']=codes[keys[0]];p.pop('scene',None)
 if len(p['bio'])>=2:continue
 t=re.sub(r'(?<=[\u3400-\u9fff，。、“”]) +(?=[\u3400-\u9fff，。、“”])','',bio.strip())
 chunks=['']
 for clause in re.split('(?<=[。！？])',t):
  if len(chunks[-1])>=100:chunks.append('')
  chunks[-1]+=clause
 p['bio']=[a for a in chunks if a];p['wiki']=True;wiki+=1
 if p['role']=='剧情人物'or p['role'].startswith('《'):
  part=re.split('[，。；！]',t)[0]
  if 3<=len(part)<=32:p['role']=part
# Shared names of temporary recruits refer back to the existing operator entries.
r=rev()
equip=defaultdict(list)
for k,v in read(E/'uniequip_table.json')['equipDict'].items():
 n=chars[v['charId']]['name']
 if n not in r:
  if n=='领主·Sharp':n='Sharp'
  elif n=='盟约·辅助干员':n='Pith'
  elif n=='“暴躁铁皮”':
   pp[n]=fresh(n);r[n]=pp[n];pp[n]['role']='临时招募单位';pp[n]['group']='集成战略'
 p=r[n]
 title=v['uniEquipName'];t=gameplain(v['uniEquipDesc'])
 if v['charId']not in roster:title='临时招募 · '+title
 arr=equip[p['name']]
 if not any(x['text']==t and x['title']==title for x in arr):
  arr.append(dict(title=title,text=t))
 p['mc']=len(arr)
js(T/'modules.js','window.MODULES',equip)
# Keep the operatives' own records, and add Chen's separate early NPC entry.
for n,k in [('陈','npc_010_chen'),('凯尔希','npc_003_kalts')]:
 p=pp[n]
 if p.get('k'):f,g=doc('dossiers/'+p['k']+'.js')
 else:f=p['files']
 for a in filesfor(k)[2]:
  if a['text'].strip()not in [b['text'].strip()for b in f]:f.append(a)
 if p.get('k'):
  p['fc']=len(f);js(T/'dossiers'/(p['k']+'.js'),'window.RECORDS["'+p['k']+'"]',[f,g])
scenes={'保存者':'bg/38_g8_storage.webp','伊莎玛拉':'cg/pic_rogue_2_50.webp','卡德霍':'cg/pic_rogue_6_43.webp','巴塞尔':'cg/pic_sandbox_1_1.webp','部族领袖':'cg/pic_sandbox_1_1.webp'}
for n,p in pp.items():
 if n in scenes:p['avatar']=p['portrait']=scenes[n]
 aliases=[n]+p['aliases']
 coords={i:[j,l]for i,j,l in p['appear']}
 if n not in ('主持人','加勒斯','“母亲”'):
  for a in aliases:
   for id_,jl in stat['appearance'].get(normn(a),{}).items():coords.setdefault(int(id_),jl)
   if p.get('fig')is None and not p.get('avatar'):
    for key in stat['faces'].get(normn(a),[]):
     if key in codes:p['fig']=codes[key];break
 p['appear']=[[i,*coords[i]]for i in books if i in coords]
 if not p.get('avatar')and p.get('fig')is None:p['scene']=True
 if p.get('fig')is not None:p.pop('scene',None)
 if p['role']=='剧情人物' and p['appear']:p['role']='《'+byid[p['appear'][0][0]]['name']+'》出场人物'
 if p.get('wiki')or (not p.get('isOperator')and not p['events']and not p['relations']and len(p['bio'])<=1):
  p['quotes']=[]
todo=defaultdict(list)
for p in pp.values():
 if 'quotes'in p:
  for i,j,l in p['appear']:todo[i].append((p,j,l))
for i,roles in todo.items():
 chapters=read(C/'stages'/f'{i}.json')
 for p,j,l in roles:
  names={normn(x)for x in [p['name'],*p['aliases']]}
  s=chapters[j]
  options=[(a,t)for a,(name,t,k)in enumerate(s['lines'])if normn(name)in names and len(t)>8 and '{@'not in t]
  if options:
   a,t=next(((a,t)for a,t in options if 22<=len(t)<=95),options[0])
   p['quotes'].append([i,j,a,s['code'],t])
  if not any(m[0]==i for m in p['milestones'])and s['intro']:p['milestones'].append([i,j,s['code'],s['intro']])
# Find the first explicit name reference in each chapter for non-speaking characters.
seek={}
for n in omitted[:]:
 bio,pics=pr[n]
 if len(bio)<9 or len(n)<3 or '占位'in n:continue
 p=fresh(n);p['bio']=[bio];p['wiki']=True
 for a in pics:
  key=norm(a)
  file=('bg/'+key[3:]if key.startswith('bg_')else 'cg/'+key)+'.webp'
  if (T/file).is_file():p['avatar']=p['portrait']=file
 p['scene']=True;seek[n]=p
for n,p in pp.items():
 if p.get('wiki')and not p['appear']and len(n)>=2:seek[n]=p
pattern=re.compile('|'.join(re.escape(a)for a in sorted(seek,key=len,reverse=True)))
for i in books:
 for j,s in enumerate(read(C/'stages'/f'{i}.json')):
  for l,(name,t,k)in enumerate(s['lines']):
   for n in pattern.findall(t):
    p=seek[n]
    if any(a[0]==i for a in p['appear']):continue
    p['appear'].append([i,j,l]);p['mentioned']=True
    if s['intro']:p['milestones'].append([i,j,s['code'],s['intro']])
for n,p in seek.items():
 if n not in pp and (p['appear']or p.get('avatar')):
  pp[n]=p;omitted.remove(n);wiki+=1
 if p['role']=='剧情人物'and p['appear']:p['role']='《'+byid[p['appear'][0][0]]['name']+'》提及人物'
for p in pp.values():
 if p.get('scene')and not p.get('avatar')and p['appear']:
  i,j,l=p['appear'][0];s=read(C/'stages'/f'{i}.json')[j]
  f=s['changes'][str(max(x for x in map(int,s['changes'])if x<=l))]
  art=('cg/'+f[1]if f[1]else 'bg/'+f[0])+'.webp'
  if (T/art).is_file():p['avatar']=p['portrait']=art
# Add explicit, sourced relationships. Off-stage roles have no assumed scene coordinates.
connections="""海伦|爱国者|海伦是爱国者的妻子，已故。
碧银|迷迭香|碧银是迷迭香小队的成员，曾带队潜入指挥塔。
薇卡|真理|切尔诺伯格陷入混乱时，薇卡与好友真理一同投奔凛冬。
弗拉基米尔·伊凡诺维奇|费奥多尔|先皇治下的扩张改变了乌萨斯，也给继任者费奥多尔留下了军方与贵族之间的难题。
安格利亚|纳斯塔霞|为使女儿不再受苦，安格利亚代替纳斯塔霞接受了实验。
安格利亚|费奥多尔|费奥多尔和纳斯塔霞都是她的孩子。
朱塞佩·德克萨斯|德克萨斯|德克萨斯的父亲，杀死自己的父亲萨尔瓦多雷后宣告家族脱离原有的秩序。
树枝骑士|瑕光|这位名叫丹尼尔的骑士在大混战中曾被瑕光击倒。
杜克|马克维茨|两人曾就杰米事件的处理交涉。
玄铁|玛恩纳|这里指与玛恩纳相识的那一位玄铁，不能以此推断其余两人的过往。
女侠|截云|截云的老师，也是朔的旧交。
方|风絮|方曾远赴萨尔贡行医，在那里收风絮为徒。
长凳|斯卡蒂|当斯卡蒂初到盐风城时，孩子抢走了她携带的项链。
托尔|塞弗林|塞弗林的儿子，曾想让贵族注意到沃伦姆德面临的危险。
须佐|星熊|星熊的父亲，做过医生，也曾保护锻冶町的居民。
米娅|利亚姆·坎贝尔|米娅与丈夫利亚姆对女儿嘉辛塔有着不同的期待。
瓦尔顿子爵|卡尔·开斯特|卡尔是他的儿子。
尤里|华法琳|尤里外出找水时误把华法琳当成怪物，后来得到了她的治疗。
阿格妮（火哨）的父亲|火哨|父亲希望火哨换到自己的位置上思考，日后能接手家里的矿业公司。
古米的父母|古米|两人因为研究工作经常离家，难以陪伴古米成长。
盖克斯基|砾|这位五月树家族的骑士给了砾成为骑士的机会。
图利奥|清道夫|曾经暗算清道夫，后来又在任务中与她合作。
巨枭|12F|12F曾追随巨枭，两人关系密切。
宁辞秋|令|为监管令，宁辞秋以钦差身份来到尚蜀。
杜遥夜|郑掌柜|杜遥夜是郑清钺的养女。
威灵顿公爵|校官|校官负责指挥威灵顿麾下的赤铁近卫队。
"""
connections=connections.strip().splitlines()
for n in omitted[:]:
 bio,images=pr[n]
 if not bio or n=='占位符':continue
 p=fresh(n);pp[n]=p;p['wiki']=True;wiki+=1;omitted.remove(n)
 p['role']=re.split('[，。；！]',bio)[0][:32];p['bio']=[bio];p['scene']=True;p['offstage']=True
p=pp['“暴躁铁皮”'];p['bio']=['临时招募单位。模组表为它单列了证章，未附个人履历。'];p['offstage']=True
pp['郁金香']['role']='罗德岛伊比利亚事务负责人'
r=rev()
for line in connections:
 n,a,t=line.split('|')
 if n not in r or a not in r:print('check relation',n,a);continue
 left,right=r[n],r[a]
 for x,y in [(left,right),(right,left)]:
  if not any(z['name']==y['name'] for z in x['relations']):x['relations'].append(dict(name=y['name'],text=t))
for p in pp.values():
 if p.get('offstage'):
  p['avatar']=p['portrait']='seal.svg'
 if p.get('wiki') and p['role']=='剧情人物'and p['bio']:
  part=re.split('[，。；！]',p['bio'][0])[0]
  if 1<len(part)<=26:p['role']=part
# Resolve ambiguous titles only within their story, and replace short word matches by sprite evidence.
generic={'？？？':(28,'纸盒头套人'),'村长':(112,'周顺'),'管家':(44,'巴特勒'),'厨子':(46,'厨子（沃伦姆德）'),'乞丐':(90,'乞丐（雅赛努斯）'),'铁皮':(53,'铁皮（盐风城）'),'墙灰':(53,'墙灰（盐风城）'),'萨满':(97,'萨满（乌萨斯）'),'“父亲”':(87,'丰川清告'),'“母亲”':(87,'丰川瑞穗'),'老汉':(10,'伊万·伊贾斯拉夫'),'导演':(0,'导演（铎铃的旧识）')}
for n,(i,t)in generic.items():
 if n not in pp:continue
 p=pp.pop(n);pp[t]=p;p['name']=t
 p['aliases']=[a for a in p['aliases']if a not in [n,t]]
 if n=='村长':p['aliases'].append('老族长')
 p['titleInStory']=[i,n]
 if n=='导演':p['scene']=True;p['offstage']=True;p['avatar']=p['portrait']='seal.svg'
 keys=[norm(x) for x in pr[n][1] if norm(x)in codes]
 if keys:p['fig']=codes[keys[0]]
 for key in ('appear','quotes','milestones'):p[key]=[j for j in p.get(key,[])if j[0]==i]
 for q in pp.values():
  for z in q['relations']:
   if z['name']==n:z['name']=t
 if n=='村长' and '老族长'in pp:merge(p,'老族长')
evidence=defaultdict(list)
for n,p in pp.items():
 if not p.get('wiki'):continue
 if p.get('mentioned')and(len(n)<3 or n in ['“巨兽”','“锹子”'])or p.get('titleInStory')or not p['appear']:
  keys=[norm(x) for x in pr.get(p.get('titleInStory',[0,n])[1],['',[]])[1] if norm(x)in codes]
  if p.get('mentioned')and len(n)<3 and len(p['appear'])>1:p['appear']=[];p['milestones']=[]
  for key in keys:
   if len(picnames[key])==1:evidence[key].append(p)
for i in books:
 for j,s in enumerate(read(C/'stages'/f'{i}.json')):
  for line,f in s['changes'].items():
   for actor in f[2].values():
    for p in evidence.get(actor.partition('#')[0],[]):
     if p.get('titleInStory')and i!=p['titleInStory'][0]:continue
     if any(a[0]==i for a in p['appear']):continue
     p['appear'].append([i,j,int(line)]);p['visual']=True
     if s['intro']:p['milestones'].append([i,j,s['code'],s['intro']])
for n,p in pp.items():
 if p.get('visual')or p.get('titleInStory'):
  p.pop('mentioned',None)
  if p['role'].startswith('《')and p['role'].endswith('提及人物'):p['role']='剧情人物'
 if not p['appear']and p['role'].endswith('提及人物'):p['role']='剧情人物'
 if n in ('宁辞秋','杜遥夜'):p['group']='炎国'
 if n=='纸盒头套人':p['role']='尤里卡遇见的直播界前辈'
dump(C/'unmatched-prts.json',omitted)
js(T/'profiles.js','window.PEOPLE',list(pp.values()))
print(len(pp),'indexed',wiki,'prts',len(omitted),'set aside',sum(len(a)for a in equip.values()),'modules',len(equip),'owners')
print('scene',[n for n,p in pp.items()if p.get('scene')][:30],'quotes',sum(len(p.get('quotes',[]))for p in pp.values()))
print('unresolved cast',[n for x in catalog for n,_ in x['cast']if n not in rev()][:12])

