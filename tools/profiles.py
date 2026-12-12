from archive import *
old=json.loads((B/'people/people.js').read_text('utf8').split('=',1)[1].strip(';\n '))
ops=read(C/'operators.json')
stat=read(C/'roles.json')
codes=read(C/'figure-index.json')
aliases="""异客 艾利奥特 沙卒
林 林雨霞
瑕光 玛莉娅
鞭刃 佐菲娅
耀骑士临光 玛嘉烈
灵知 诺希斯
维娜·维多利亚 维娜
死芒 爱布拉娜
焰影苇草 拉芙希妮
圣约送葬人 费德里科
塑心 阿尔图罗
斥罪 拉维妮娅
流明 乔迪
艾丽妮 审判官艾丽妮
忍冬 英格丽
裁度 卢奇诺
山 安东尼 安东尼·西蒙
森蚺 祖玛玛
鸿雪 阿芙朵嘉
至简 斯第奇 斯第奇·画布
龙舌兰 埃内斯托
羽毛笔 拉菲艾拉
涤火杰西卡 杰西卡·布林雷
烈夏 罗莎琳
阿方索 船长阿方索
叶莉莎 叶莉莎女大公
旅骨 纳乔
初雪 恩雅
银灰 恩希欧迪斯
星源 埃琳娜
凛冬 索尼娅
早露 娜塔莉娅
伺夜 莱昂图索
珊比 塔妮
谬因 洛伦茨
傀影 卢西恩
卡门 圣徒卡门
羽生萌萌香 萌萌香
三船光平 三船
白铁 费斯特
焰尾 索娜
琴柳 简妮 简·薇洛
灰毫 格蕾纳蒂
野鬃 艾沃娜
远牙 查丝汀娜
白金 欣特莱雅
空弦 席德佳
深靛 艾莉亚
澄闪 苏茜
棘刺 伊西多
水灯心 布莉吉
寒檀 西蒙娜
余 小大厨
重岳 朔
罗小黑 小黑
温米 小锅盖
新约能天使 蕾缪乐
见行者 艾泽尔
万顷 禾生
和弦 阿赫茉妮
止颂 莱辛
时隙 阿梅利亚
天空盒 高登
贝洛内 德米特里 德米特里·贝洛内 德米特里·切塔尔多
苍苔 埃尼斯
深巡 西昆妲
空构 斯普莉雅
深律 米夏埃尔 米夏
渡桥 珀耳
录武官 云青萍
复奏 莉泽尔
初旬 露希拉 露希拉·奥帕尔
裂响 瑭雅
但书 黛丝特
讯使 魏斯
衡沙 拉恕尔
松桐 森内 森内彻
海霓 卢契拉
U-Official 尤里卡 主播U
Miss.Christine 克里斯汀小姐
瑰盐 帕斯卡拉
德·托莱多 特菲
崖心 恩希亚
风丸 记录员凯特
信仰搅拌机 帕特里奇昂
刺玫 玛格达尔
雪猎 茱安娜
冬时 科谢尼娅
波卜 埃利西奥
响石 费尔南
莎草 阿娜特
聆音 努艾达
折桠 别乔克
谜图 菲舍尔
乌啾 乌克西克
维伊 斯乔帕
行箸 宁茵
摆渡人 赞索斯
隐现 里凯莱
杏仁 罗拉
薇薇安娜 烛骑士
文月 魏文月
阿勒黛 铣痕
科西切 科西切公爵
鼠王 林舸瑞
克丽斯腾 克丽斯腾·莱特
大鲍勃 鲍勃
最后的蒸汽骑士 “最后的蒸汽骑士”
保存者 “保存者”
艾雅法拉 阿黛尔
安洁莉娜 安杰莉娜
爱国者 博卓卡斯替
霜星 叶莲娜
浮士德 萨沙
梅菲斯特 伊诺
魏彦吾 魏总督
弑君者 柳德米拉
艾露猫 随从艾露猫
菈玛莲 女妖之主
惊蛰 麟青砚
博士 巴别塔的恶灵
普瑞赛斯 普瑞赛斯""".splitlines()
extra={a.split()[0]:a.split()[1:]for a in aliases}
manual={}
for f in sorted(Path('tools').glob('lives*.txt')):
 for line in f.read_text('utf-8-sig').splitlines():
  if line.strip():
   n,role,race,origin,group,bio,rel=line.split('|')
   manual[n]=dict(role=role,race=race,origin=origin,group=group,bio=bio.split('~'),relations=[dict(name=z.partition('/')[0],text=z.partition('/')[2]) for z in rel.split('~') if z])
people={};reverse={}
def add(o):
 n=o['name']
 a=list(dict.fromkeys(o.get('aliases',[])+extra.get(n,[])))
 o['aliases']=[x for x in a if x!=n and (x not in ops or x=='维什戴尔' and n=='W')]
 for k in [n]+o['aliases']:reverse[k]=n
 people[n]=o
for o in old:
 n=o['name']
 if n=='W':o['aliases']=[x for x in o['aliases']if x!='维什戴尔']
 o.pop('scenes')
 add(o)
for n,op in ops.items():
 if n in people:continue
 k=op['k'];d=chars[k]
 tag=gameplain(d.get('itemUsage')or d.get('itemDesc')or'干员档案')
 add(dict(name=n,aliases=[d['appellation']]if d.get('appellation')and len(d['appellation'])>1 and d['appellation']not in ops else [],role=tag,group=(d.get('displayNumber')or'罗德岛')+' · 干员',avatar='avatars/'+k+'.webp',source='https://prts.wiki/w/'+p.quote(n),isOperator=True,**op))
roles=collections.defaultdict(dict)
canonical={a:n for n,aliases in extra.items()for a in aliases if a not in ops}
for x in catalog:
 for n,note in x['cast']:
  n=canonical.get(n,reverse.get(n,n));roles[n][x['id']]=note
for name in [*roles,*manual,*[n for n,v in stat['tally'].items()if v>=90 and len(n)<15]]:
 name=canonical.get(name,name)
 if name in people or name in reverse:continue
 acts=roles.get(name,{})
 add(dict(name=name,role=next(iter(acts.values()),'剧情人物'),group='剧情人物',isOperator=False,source='https://prts.wiki/w/'+p.quote('剧情角色一览')))
summaries={i:[(j,s['code'],s['intro']) for j,s in enumerate(read(C/'stages'/f'{i}.json'))if s['intro']]for i in books}
for n,pr in people.items():
 if n in manual:pr.update(manual[n])
 names=[n]+pr['aliases'];refs={};img=None
 for alias in names:
  a=alias.strip('“”')
  for did,coords in stat['appearance'].get(a,{}).items():
   if n=='主持人' and int(did)!=26:continue
   if n=='加勒斯' and int(did)!=105:continue
   refs.setdefault(int(did),coords)
  for k in stat['faces'].get(a,[]):
   if img is None and k in codes:img=codes[k]
 pr['fig']=img
 if n in roles:
  for i in roles[n]:refs.setdefault(i,[0,0])
 pr['appear']=[[i,*refs[i]]for i in books if i in refs]
 pr['roles']=roles.get(n,{})
 pr['milestones']=[]
 for idx,j,l in pr['appear']:
  story=[]
  for number,code,desc in summaries[idx]:
   if any(t in (desc.replace('维多利亚','')if t=='多利'else desc) for t in names if len(t)>1 or t in ['W','陈','黍','夕','煌','锏']):
    story.append([idx,number,code,desc])
  if story:
   pr['milestones'].append(story[0])
   if len(story)>2:pr['milestones'].append(story[len(story)//2])
   if len(story)>1:pr['milestones'].append(story[-1])
 if pr['role']=='剧情人物' and pr['appear']:
  pr['role']='《'+byid[pr['appear'][0][0]]['name']+'》出场人物'
 if not pr.get('bio'):
  pr['bio']=[pr['role']]if pr['role']!='剧情人物'else []
 if not pr.get('avatar')and img==None:
  pr['scene']=True
 if not pr.get('portrait') and not pr.get('fig')and pr.get('avatar'):pr['portrait']=pr['avatar']
 if not pr.get('events'):pr['events']=[]
 if not pr.get('relations'):pr['relations']=[]
 if n in ('魏彦吾','文月'):
  k='npc_2005_wywu'if n=='魏彦吾'else 'npc_2006_fmzuki'
  pr['files']=filesfor(k)[2]
 if n=='Pith':pr['isOperator']=True
 if n not in ('博士','凯尔希','W')and pr.get('isOperator')and n in ops:
  for key in ('k','fc','rc'):pr[key]=ops[n][key]
  pr.pop('files',None);pr.pop('records',None)
js(T/'profiles.js','window.PEOPLE',list(people.values()))
print(len(people),len(roles),'no portrait',[n for n in roles if people[n].get('scene')])
print('missing',[(n,reverse.get(n)) for n in roles if n not in people])
print('unlinked',[(n,t['name'])for n,pr in people.items()for t in pr['relations']if t['name'] not in reverse][:15])

