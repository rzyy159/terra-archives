from source import *
base='https://torappu.prts.wiki/assets/'
v=json.loads((C/'variable.json').read_text('utf8'))
chars={a.lower():b for a,b in json.loads((C/'avg/character.json').read_text('utf8')).items()}
scripts=[(C/f'story{i}.txt').read_text('utf8').strip() for i in range(23)]
alltext='\n'.join(scripts)
def arg(cmd,key):
 return set(re.findall(r'(?i)\[(?:'+cmd+r')\([^\n]*?\b'+key+r'\s*=\s*"([^"]+)"',alltext))
sprites=sorted(arg('charslot|charactercutin','name')-{'char_empty'})
backgrounds={i.lower() for i in arg('background|backgroundtween','image')|arg('interlude','name')|{t for g in arg('gridbg','imagegroup') for t in g.split('/')}}
musics=sorted(arg('playmusic','key')|arg('playmusic','intro'))
def audio(n):
 return v[n[1:]].lower().replace('sound_beta_2','audio').replace('#','__')+'.mp3'
def character(s):
 k,_,exp=s.partition('#');c=chars[k.lower()]
 a=next((x for x in c['array'] if x['name']==exp or x['name']==k+'_'+exp or x.get('alias')==exp),c['array'][0])
 if a.get('image'):return (a['image'],)
 g=c['groups'][a['group']]
 return g['base'],a['face'],g['faceRect']
if __name__=='__main__':
 todo=['avg/background/'+n+'.png' for n in sorted(backgrounds)]
 for k in sprites:
  todo+=['avg/characters/'+n+'.png' for n in character(k)[:2]]
 todo+=[audio(m) for m in musics]
 def load(x):
  for i in range(2):
   if get(C/x,base+p.quote(x),timeout=28,silent=not i):break
   time.sleep(.8)
  time.sleep(.23)
 print(len(sprites),len(musics),len(backgrounds),len(set(todo)),flush=True)
 batch(load,list(dict.fromkeys(todo)),5)
