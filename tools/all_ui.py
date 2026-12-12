from books import *
from playwright.sync_api import sync_playwright
def run(b):
 page=b.new_page(viewport=dict(width=375,height=805),is_mobile=True,has_touch=True)
 errors=[];tested=0;tot=0;issues=[]
 page.on('pageerror',lambda e:errors.append([i,str(e)[:120]]))
 page.on('requestfailed',lambda r:errors.append([i,r.url[-78:]])if 'ERR_ABORTED'not in r.failure else None)
 page.on('request',lambda r:errors.append([i,r.url[:68]])if r.url.startswith('http')else None)
 page.set_default_timeout(4000)
 ev=page.evaluate
 for i in order:
  try:
   page.goto((T/'read.html').resolve().as_uri()+'?id='+str(i))
   r=ev("""()=>{
    let issues=[];
    function fit(s){if(document.documentElement.scrollWidth>innerWidth+1)issues.push('overflow '+s)}
    fit('home');
    if(!document.querySelector('.hero'))throw new Error('no home');
    if(!book.cast.every(c=>who(c[0])))throw new Error('missing role');
    cmd.tab('recap');fit('recap');
    if(!recap.length||$$('.recap').length!==recap.length)throw new Error('recap count');
    for(const r of recap){
     if(!stages[r.stage]||!r.cast.every(n=>who(n))||!r.paragraphs.length)throw new Error('recap '+r.title)
    }
    if($$('.recapPerson').length!==recap.flatMap(r=>r.cast).length)throw new Error('missing cast links');
    cmd.sections();fit('brief');
    if($$('.brief').length!==stages.length)issues.push('brief count '+$$('.brief').length+'/'+stages.length);
    for(const p of primaryNames){cmd.person(p.i);cmd.bio(p.i,1);cmd.bio(p.i,2);cmd.bio(p.i,5);cmd.dismiss()}
    if(supplements.length){
     if(supplements.length!==APPENDICES[volumeId])issues.push('supplements missing');
     cmd.tab('supp');fit('supp');
     const tabs=[...new Set(supplements.map(r=>r[0]))];
     for(const [j,kind] of tabs.entries()){
      cmd.extra(j);
      const items=$$('.supp');
      if(items.length!==supplements.filter(r=>r[0]===kind).length)issues.push('count '+kind);
      for(const el of items){fillExtra(el);if(!el.querySelector('.recordText')?.textContent.trim())issues.push('empty '+el.id)}
     }
    }else if(APPENDICES[volumeId])issues.push('missing supplement');
    cmd.go('media');fit('media');
    cmd.go('cast');fit('cast');
    if(supporting.length){cmd.minor(0);cmd.dismiss()}
    let n=0;
    for(const [j,s] of stages.entries()){
     if(!s.lines.length)throw new Error('empty '+j);
     cmd.read('novel',j,0);
     if($$('.passage').length!==s.lines.length)throw new Error('missing rows '+j);
     cmd.read('vn',j,0);
     if(Object.keys(s.choices).length){
       let q=+Object.keys(s.choices)[0];jumpLine(q);
       if(!document.querySelector('.choice'))issues.push('choice '+j);
       cmd.choose(0);
     }
     cmd.read('vn',j,s.lines.length-1);
     if(!document.querySelector('#dial').textContent.trim())throw new Error('no line '+j);
     n+=s.lines.length
    }
    return [n,issues,stages.length]
   }""")
   tot+=r[0];tested+=r[2]
   if r[1]:issues.append([i,r[1]])
  except Exception as e:errors.append([i,str(e)[:240]])
  if tested%7==0 or i==order[-1]:
   dump(C/'ui-test.json',dict(i=i,tested=tested,lines=tot,errors=errors,issues=issues))
 print('tested',tested,tot,'errors',len(errors),errors[:3],'issues',len(issues),issues[:3])
 page.close()
with sync_playwright()as p:
 b=p.chromium.launch(channel='msedge',headless=True);run(b);b.close()
