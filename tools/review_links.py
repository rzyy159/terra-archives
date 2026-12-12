from books import *
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
import re
links=[u for u in re.findall(r'\]\(([^)]+)\)',Path('全篇回顾版验收记录.md').read_text('utf8')) if not u.startswith('https:')]
for url in links:
 assert Path(urlsplit(url).path).is_file(),url
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True)
 page.set_default_timeout(3500)
 err=[]
 page.on('pageerror',lambda e:err.append(str(e)))
 page.on('request',lambda r:err.append(r.url) if r.url.startswith('http')else None)
 for url in dict.fromkeys(links):
  if '.html' not in url: continue
  page.goto(Path('.').resolve().as_uri()+'/'+url)
  if 'mode=vn'in url:
   page.wait_for_selector('#cast canvas')
   page.wait_for_timeout(340)
   page.screenshot(path=str(C/'water-final.png'))
   print('vn',page.evaluate('[book.name,pos.s,pos.l,screenName]'))
  if 'page=recap'in url:
   print('summary',page.evaluate('[book.name,storyTab,recap.length]'))
   if 'id=115' in url:
    page.locator('#sum1 .recapPerson').filter(has_text='珀耳').first.click()
    assert page.locator('.bioHead h2').inner_text()=='渡桥'
  assert page.evaluate('document.body.innerText.length>30')
 print('links',len(links),'errors',err[:3])
 assert not err
 b.close()
