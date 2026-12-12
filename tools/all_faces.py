from books import *
from playwright.sync_api import sync_playwright
with sync_playwright()as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport=dict(width=1000,height=760))
 issues=[]
 page.on('pageerror',lambda e:issues.append(str(e)))
 page.on('requestfailed',lambda r:issues.append(r.url[-75:])if 'ERR_ABORTED'not in r.failure else None)
 page.goto((T/'read.html').resolve().as_uri()+'?id=34&s=1&l=1&mode=vn')
 page.wait_for_selector('#cast canvas')
 ev=page.evaluate
 ev("""()=>{
 const grid=document.createElement('div');
 grid.id='gridAudit';
 grid.style='position:fixed;background:#475365;display:grid;grid-template-columns:repeat(4,250px);z-index:99;inset:0';
 document.body.append(grid);
 }""")
 special=[8137,8970,1648,7025,5150,1537,2060,2065,2089,5834,8960,1817]
 ev("""async list=>{
 $('cast').replaceChildren();
 $('gridAudit').innerHTML=list.map(id=>{
  let [base,face,x,y,w,h,W,H]=sprites[id],scale=160/Math.max(w,h);
  return '<div style="position:relative;width:250px;height:250px;overflow:hidden;border:1px solid #171b20"><div style="position:absolute;left:'+(125-scale*(x+w/2))+'px;top:'+(125-scale*(y+h/2))+'px;width:'+W*scale+'px;height:'+H*scale+'px">'+actor(id).replace('class="actor"','class="actor" style="inset:0"')+'</div></div>'
 }).join('');
 $('cast').appendChild($('gridAudit'));
 await Promise.all([...$('gridAudit').querySelectorAll('img')].map(im=>im.decode()))
 }""",special)
 page.wait_for_function("document.querySelectorAll('#gridAudit canvas').length===12")
 page.screenshot(path='cache/exception_grid.png')
 ev("""()=>{document.body.append($('gridAudit'));$('gridAudit').replaceChildren()}""")
 result=ev("""async()=>{
 let count=0,failed=[],canvases=0;
 let groups=new Map();
 sprites.forEach((a,id)=>{if(a.length>1){if(!groups.has(a[0]))groups.set(a[0],[]);groups.get(a[0]).push(id)}});
 let ids=Array.from(groups.values()).flat();
 const grid=$('gridAudit');
 grid.style.visibility='hidden';
 for(let j=0;j<ids.length;j+=40){
  grid.innerHTML=ids.slice(j,j+40).map(actor).join('');
  await Promise.all([...grid.querySelectorAll('img')].map(im=>im.decode()));
  await new Promise(resolve=>setTimeout(resolve,10));
  for(const el of grid.children){
   const [base,face]=el.children;
   if(!el.dataset.ready||getComputedStyle(face).visibility!=='visible')failed.push(el.dataset.art);
   count++;
  }
 }
 grid.remove();
 const stage=$('cast');
 const sample=[...groups.values()].map(g=>g[g.length-1]);
 for(let j=0;j<sample.length;j+=4){
  stage.innerHTML=sample.slice(j,j+4).map(actor).join('');
  await Promise.all([...stage.querySelectorAll('img')].map(im=>im.decode()));
  await new Promise(resolve=>setTimeout(resolve,10));
  for(const el of stage.children){
   let c=el.querySelector('canvas');
   if(!c||c.width!==sprites[el.dataset.art][6])failed.push('canvas '+el.dataset.art);
   else canvases++;
  }
 }
 return {count,canvases,failed};
}""")
 result['errors']=issues
 dump(C/'audit-browser.json',result)
 print(str(result)[:350])
 b.close()
