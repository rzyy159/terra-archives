from books import *
from playwright.sync_api import sync_playwright
with sync_playwright()as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=b.new_page(viewport=dict(width=w,height=h),is_mobile=w<500,has_touch=w<500)
  page.set_default_timeout(6500)
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)[:90]))
  page.on('requestfailed',lambda r:errors.append(r.url[-90:])if 'ERR_ABORTED'not in r.failure else None)
  page.on('request',lambda r:errors.append(r.url[:64])if r.url.startswith('http')else None)
  ev=page.evaluate
  def find(q):
   page.goto((T/'index.html').resolve().as_uri())
   page.locator('#query').fill(q)
   page.locator('.quickRecap').first.wait_for()
   page.wait_for_timeout(260)
  def click(k):
   page.locator(k).first.click()
  def shot(name):
   page.wait_for_timeout(350)
   assert ev("document.documentElement.scrollWidth<=innerWidth+1")
   page.screenshot(path=str(C/(name+str(w)+'.png')))
  find('布莉吉')
  assert '挽歌燃烧殆尽' in page.locator('#list').inner_text()
  shot('route')
  if w>500:
   click('.quickPerson')
   page.wait_for_selector('.bioHead')
   print('card',page.locator('.bioHead h2').inner_text())
  find('十字路口')
  click('[aria-label="十字路口 · 剧情回顾"]')
  page.wait_for_selector('.recapPerson')
  print('quick',w,ev('[book.name,storyTab,document.querySelector("#tabs").getBoundingClientRect().top]'))
  assert ev("volumeId===118&&storyTab==='recap'")
  shot('summary')
  click('#sum3 .recapPerson')
  assert page.locator('.bioHead h2').inner_text()=='伊雷妮'
  shot('union')
  ev('cmd.bio(who("伊雷妮").i,5)')
  page.locator('.storyLinks').evaluate('e=>e.open=true')
  click('[data-do^="toRecap:80:"]')
  page.wait_for_selector('#sum0')
  assert ev("volumeId===80&&storyTab==='recap'")
  print('linked',ev('[book.name,document.querySelector("#sum0").getBoundingClientRect().top]'))
  click('#sum0 [data-do^="read:novel:"]')
  page.wait_for_selector('.passage')
  ev('cmd.exitRead()')
  assert ev("storyTab==='recap'&&screenName==='home'")
  find('水月与深蓝之树')
  click('.quickRecap')
  page.wait_for_selector('.branchNote')
  shot('branches')
  print('errors',errors[:6])
  assert not errors
  page.close()
 b.close()
