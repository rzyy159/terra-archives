from avatars import *
review=read(E/'story_review_table.json')
named={v['name']:v for v in review.values()if v['entryType']!='NONE'}
def txt(path):return (S/(path+'.txt')).read_text('utf-8-sig')
def special(i):
 if i==21:return ['activities/act17d1/level_act17d1_entry','obt/legion/system_legion_01','activities/act1vautochess/level_act1vautochess_entry']
 if i==22:return ['activities/act5d1/ui_act5d1_cc','obt/rune/ui_rune_overall_cc','obt/rune/rune_season_0_1/ui_rune_season_0_1_cc']
 if i==23:return ['activities/act1lock/level_act1lock_'+k for k in ['entry','st01','st02']]
 if i==25:return ['activities/act8d2/level_act8d2_entry']
 if 26<=i<=31:
  a='act17d7' if i==26 else 'act%dfun'%(i-24)
  return ['activities/'+a+'/level_'+a+'_entry']+[f.relative_to(S).as_posix()[:-4] for f in sorted((S/'activities'/a).glob('level_*_end.txt'))]
 if 32<=i<=38:
  base='activities/act12d6/level_act12d6_'if i==32 else 'obt/roguelike/ro%d/level_rogue%d_'%(i-32,i-32)
  return [base+'entry']+[f.relative_to(S).as_posix()[:-4] for f in sorted((S/base).parent.glob('*ending_*.txt'))]
 if i==39:return ['activities/act1sandbox/level_act1sandbox_'+k for k in ['entry','ending_1','ending_2','ending_3']]
 a='sandbox_'+str(i-39)
 return ['obt/sandboxperm/'+a+'/'+a+'_'+k for k in (['entry','ending_1','ending_2','1','ending_3'] if i==40 else ['entry','ending_1','ending_2','ending_3','ending_4','xb2smy','xb2amy'])]
def files(x):
 i=x['id']
 if x['name'] in named:
  a=[item['storyTxt']for item in named[x['name']]['infoUnlockDatas']]
  if i==54:a.insert(1,'activities/act12side/level_act12side_tr01_end')
  if i==55:a+=['activities/act13side/level_act13side_hidden_st0'+str(j)for j in range(1,4)]
  if 11<=i<=14:a.insert(0,'obt/main/'+('level_main_9_chapter_recap' if i==11 else 'main_%d_zone_enter'%(i-2)))
 else:a=special(i)
 assert len(a)==len(x['links']),(i,len(a),len(x['links']))
 return a
books={x['id']:files(x)for x in catalog}
byid={x['id']:x for x in catalog}
# The two variants are grouped with the ordinary 15-17 ending in the client.
_v=byid[17]['links']
byid[17]['links']=_v[:19]+_v[23:25]+_v[19:23]
order=[*range(2,20),*range(32,39),45,52,53,59,67,42,48,55,63]+[i for i in books if i not in {*range(2,20),*range(32,39),45,52,53,59,67,42,48,55,63}]
if __name__=='__main__':
 ops=collections.Counter();capture={};args={};data=collections.defaultdict(set)
 for i in order:
  for f in books[i]:
   for line in txt(f).splitlines():
    line=line.strip()
    if not line.startswith('['):continue
    op=re.split(r'[=(\]]',line[1:],maxsplit=1)[0].lower();ops[op]+=1
    capture.setdefault(op,line[:150])
    a=re.findall(r'(\w+)\s*=\s*"([^"]*)"',line.partition(']')[0])
    args.setdefault(op,set()).update(k.lower()for k,v in a)
    for k,v in a:
     if v:data[(op,k.lower())].add(v)
 print(len(books),sum(len(x)for x in books.values()))
 print([(op,n)for op,n in ops.most_common()if n>10])
 for op in ['charslot','character','image','background','charactercutin','multiline','sticker','animtext','decision','predicate','subtitle','playmusic']:
  print(op,capture.get(op),[(k,len(data[(op,k)]))for k in args.get(op,()) if k in ['image','name','name2','key','intro']])
 dump(C/'op.json',{k:[ops[k],v,list(args[k])]for k,v in capture.items()})
