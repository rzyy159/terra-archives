from books import *
from playwright.sync_api import sync_playwright
from PIL import Image
def run(b):
 page=b.new_page(viewport=dict(width=1440,height=960))
 err=[]
 page.on('pageerror',lambda e:err.append(str(e)))
 page.on('requestfailed',lambda r:err.append(r.url[-90:]) if 'ERR_ABORTED'not in r.failure else None)
 page.on('request',lambda r:err.append(r.url[:60]) if r.url.startswith('http') else None)
 page.set_default_timeout(3600)
 ev=page.evaluate
 def goto(i):page.goto((T/'read.html').resolve().as_uri()+'?id='+str(i))
 def click(v):page.locator('[data-do="'+v+'"]').first.click()
 def snap(name):
  page.wait_for_timeout(200)
  path=C/(name+'.png');page.screenshot(path=str(path))
  im=Image.open(path);im.thumbnail((1024,960));im.save(path)
 def size(w,h):page.set_viewport_size(dict(width=w,height=h))
 try:
  page.goto((T/'index.html').resolve().as_uri());snap('time')
  page.locator('#query').fill('黑暗时代');page.locator('#list h3 button').first.click()
  page.wait_for_selector('.heroBody');snap('new')
  print(ev('[volumeId,book.name,stages.length,featured.length,people.length]'))
  click('tab:recap');snap('synopsis')
  ev('cmd.read("vn",3,18)');snap('story')
  ev('cmd.mark();cmd.exitRead();cmd.person(who("霜星").i)');snap('frost')
  ev('cmd.dismiss();cmd.person(who("陈").i);cmd.bio(who("陈").i,3)')
  page.wait_for_selector('#bioContent summary');page.locator('#bioContent summary').first.click();snap('doc')
  ev('cmd.dismiss();cmd.global()');page.locator('#qAll').fill('巴别塔的恶灵')
  page.wait_for_function('document.getElementById("entries").innerText.includes("找到")',timeout=16000);snap('gg')
  print(ev('$("entries").innerText.slice(0,26)'))
  size(390,850);goto(34);snap('if');click('tab:supp');snap('extra')
  ev('cmd.extra(1);document.querySelector(".supp").open=true');snap('ifExtra')
  goto(2);snap('newSmall');click('go:cast');snap('casts')
  goto(31);snap('april')
  goto(75);snap('same')
  goto(12);ev('cmd.read("novel",0,0)');click('video:0');page.wait_for_timeout(700);print(ev('[panel.querySelector("video").currentTime,panel.querySelector("video").error?.code]'))
  ev('cmd.dismiss();cmd.read("novel",4,28)');snap('mobnovel')
  ev('cmd.read("vn",4,28)');snap('mobplay')
 finally:print('errors',len(err),err[:6]);page.close()
with sync_playwright()as p:
 b=p.chromium.launch(channel='msedge',headless=True);run(b);b.close()
