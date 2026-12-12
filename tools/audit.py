from source import *
sys.path.insert(0,'cache/lib')
from playwright.sync_api import sync_playwright
from PIL import Image
def audit_assets():
 data=json.loads((B/'story.js').read_text('utf8')[13:-1])
 pics=set()
 for stage in data['stages']:
  for bg,cg,slots,focus,music in stage['changes'].values():
   assert (B/'bg'/f'{bg}.webp').is_file(),bg
   if cg:
    pics.add(cg)
    assert (B/'cg'/f'{cg}.webp').is_file(),cg
   if music:
    for song in music:
     if song:assert (B/'audio'/f'{song}.mp3').stat().st_size>200,song
   for k in slots.values():
    for n in data['sprites'][k][:2]:
     assert (B/'actors'/f'{n}.webp').is_file()
 assert pics==set(data['gallery'])
 imgs=list(B.rglob('*.webp'))
 for img in imgs:
  with Image.open(img) as im:im.verify()
 print(len(imgs),'WebP images verified. All scene references valid.')
def audit_ui(p):
 b=p.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport=dict(width=393,height=852),is_mobile=True,has_touch=True)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('request',lambda req:errors.append(req.url) if req.url.startswith('http') else None)
 page.on('requestfailed',lambda req:errors.append(req.url+' '+req.failure) if 'ERR_ABORTED' not in str(req.failure) else None)
 page.set_default_timeout(5000)
 page.goto((B/'index.html').resolve().as_uri())
 ev=page.evaluate
 def check(code):assert ev(code),code
 def snap(n):
  page.wait_for_timeout(220)
  page.screenshot(path=f'cache/{n}.png')
 def size(w,h):page.set_viewport_size(dict(width=w,height=h))
 print('profiles',ev("""() => {
 for(const p of people){
   cmd.person(p.i);
   for (const key of [0,1,2,3,4,5])cmd.bio(p.i,key);
   if(p.relations.some(r=>!who(r.name)))throw Error(p.name+' relationship');
   cmd.dismiss()
 }
 for(const n of supporting){cmd.minor(n.i);cmd.dismiss()}
 for(const k of pictures){cmd.picture(k);cmd.dismiss()}
 return [people.length,supporting.length,supporting.filter(n=>n.id!=null).length,pictures.length]
 }"""))
 print('readers',ev("""() => {
 let count=0,choices=0;
 for(const [s,stage] of stages.entries()){
  cmd.read('novel',s,0);
  if($$('.passage').length!==stage.lines.length)throw Error('passage count');
  for(const [l,[name,text,kind]] of stage.lines.entries()){
   count++;
   if(kind==='response')choices++;
   const div=document.createElement('div');div.innerHTML=fmt(text);
   if($('r'+l).children[1].textContent!==div.textContent||$('r'+l).children[0].textContent!==name)throw Error('text '+s+' '+l);
  }
  cmd.read('vn',s,stage.lines.length-1);
  if(!document.querySelector('.end'))throw Error('no end at '+s);
 }
 return [count,choices]
 }"""))
 ev("cmd.read('novel',4,263)")
 check("""$$('#r263 .link').map(b=>b.dataset.do).join(',')==='person:26,person:15'""")
 ev("cmd.read('vn',7,101)")
 snap('cgMobile')
 ev("cmd.read('vn',17,129)")
 snap('captionMobile')
 ev("cmd.read('novel',6,17)")
 page.locator('#r17 .by .link').tap()
 check('panel.open')
 ev('cmd.bio(15,3)')
 page.locator('#bioContent summary').first.tap()
 snap('mobileFile')
 ev('window.terraBack()')
 check('pos.s===6&&pos.l===17&&!panel.open')
 ev('cmd.settings()')
 page.fill('#nickname','A<o>&')
 page.select_option('#paper','light')
 page.locator('[data-do="apply"]').tap()
 check("prefs.light&&prefs.nick==='A<o>&'&&pos.l===17")
 snap('light')
 for w,h in [(320,620),(360,800),(393,852),(768,1024),(850,400),(1280,720)]:
  size(w,h)
  issues=ev("""() => {
    const issues=[];
    function check(label){
      const width=document.documentElement.scrollWidth;
      if(width>innerWidth+1)issues.push([label,width,innerWidth]);
    }
    for(const k of Object.keys(panels)){cmd.go(k);check(k)}
    cmd.go('home');cmd.tab('recap');check('recap');cmd.tab('directory');
    cmd.read('novel',6,4);check('novel');
    cmd.read('vn',17,129);check('vn');
    if(document.querySelector('.speech').getBoundingClientRect().top<25)issues.push('caption top');
    return issues
  }""")
  if issues:print('issues',w,h,issues)
 print('UI errors',errors[:4])
 assert not errors
 b.close()
if __name__=='__main__':
 audit_assets()
 with sync_playwright() as p:audit_ui(p)

