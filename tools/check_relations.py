from books import *
from playwright.sync_api import sync_playwright
with sync_playwright()as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 for w,h in [(390,844),(1280,860)]:
  page=b.new_page(viewport=dict(width=w,height=h),is_mobile=w<500,has_touch=w<500)
  page.set_default_timeout(5200)
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)[:150]))
  page.on('requestfailed',lambda r:errors.append(r.url[-80:])if 'ERR_ABORTED'not in r.failure else None)
  page.on('request',lambda r:errors.append(r.url[:60])if r.url.startswith('http')else None)
  ev=page.evaluate
  page.goto(Path('人物关系速查.html').resolve().as_uri())
  print(w,ev('[current.name,PEOPLE.length,document.querySelectorAll(".row").length,document.documentElement.scrollWidth]'),flush=True)
  assert ev("document.querySelectorAll('.row').length===PEOPLE.filter(p=>p.relations.length).length")
  page.wait_for_timeout(230)
  page.screenshot(path=str(C/f'relations{w}.png'))
  page.locator('.tie').first.click()
  page.locator('#back').click()
  assert ev("current.name==='特雷西斯'")
  page.fill('#q','杜卡雷')
  page.locator('.row').first.click()
  assert ev("current.name==='血魔大君'")
  print(ev("""()=>{
   let n=0,issues=[];
   for(const p of PEOPLE){
    if(!p.relations.length)continue;
    current=p;detail();
    n+=document.querySelectorAll('#detail>.ties .tie').length;
    if(document.documentElement.scrollWidth>innerWidth+1)issues.push(p.name)
   }
   return [n,issues.slice(0,10)]
  }"""))
  page.fill('#q','伊雷妮')
  page.locator('.row').first.click()
  page.locator('.open').click()
  page.wait_for_selector('.bioHead')
  assert page.locator('.bioHead h2').inner_text()=='伊雷妮'
  print('errors',errors[:4],flush=True)
  assert not errors
  page.close()
 b.close()
