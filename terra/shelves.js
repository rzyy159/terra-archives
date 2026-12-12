'use strict';
function relatedBooks(){
 const list=Object.entries(VOLUMES).filter(([i,v])=>+i!==volumeId&&v.series===book.series);
 const prev=volumeId>2&&volumeId<=19?volumeId-1:null,next=volumeId<19?volumeId+1:null;
 let ids=Array.from(new Set([prev,next,...list.map(v=>+v[0])].filter(Boolean)));
 return `<div class="boxHead"><h2>关联篇章</h2>${btn('timeline','时间轴 '+icon('right',14),'more')}</div>`+
 ids.map(i=>btn('visit:'+i,esc(VOLUMES[i].name)+icon('right',15),'lineBtn')).join('')+
 `<div class="boxHead"><h2>阅读状态</h2></div>`+btn('complete',finished()?'✓ 已读 · 撤销':'标记整篇已读','secondary')
}
function state(){try{return JSON.parse(localStorage.getItem('terra-v1'))||{stars:[],history:[],read:[]}}catch{return {stars:[],history:[],read:[]}}}
function finished(){return state().read.includes(volumeId)}
cmd.complete=()=>{let s=state();if(finished())s.read=s.read.filter(x=>x!==volumeId);else s.read.push(volumeId);localStorage.setItem('terra-v1',JSON.stringify(s));document.querySelector('[data-do="complete"]').textContent=finished()?'✓ 已读 · 撤销':'标记整篇已读'};
cmd.visit=(id,s,l,mode)=>{if(+id===volumeId){if(s!=null)cmd.read(mode||prefs.mode,s,l);else go('home');return}
 location.href=libraryLink(+id)+(s==null?'':'&s='+(+s)+'&l='+(+l)+'&mode='+(mode||prefs.mode))
};
cmd.video=i=>{
 const s=stages[i];track.pause();playingWanted=false;
 openPane('过场　/　'+s.title,`<video controls playsinline autoplay src="${s.video}"></video>`,'galleryDialog')
};
function introduce(p){
 const role=p.roles[volumeId];
 return (p.offstage?'<small>未找到独立立绘，以馆徽标记。</small>':p.scene?'<small>配图为关联场景</small>':'')+(role&&p.role!==role?`<div class="notice">${esc(p.role)}</div>`:'')+
 p.bio.filter(t=>t!==role&&t!==p.role).map(t=>`<p>${linked(t)}</p>`).join('')+
 (p.wiki?'<small class="muted">人物资料摘编自 PRTS 维基「剧情角色一览」</small>':'')+
 (p.visual?'<p class="muted">关联场景依据剧情立绘定位，同一立绘可能由多名配角共用。</p>':p.mentioned?'<p class="muted">关联剧情按文中提及的姓名索引，人物可能并未在场。</p>':'')+
 (p.quotes?.length?'<h3>署名台词</h3>'+p.quotes.slice(0,3).map(([i,j,l,code,t])=>btn('visit:'+i+':'+j+':'+l,'<small>'+esc(VOLUMES[i].name+'　/　'+code)+'</small><span>'+esc(t)+'</span>','result')).join(''):'')+
 (p.bio.length<2&&!p.quotes?.length?events(p,3):'')+
 (p.appear.length?btn('bio:'+p.i+':5','关联剧情 '+icon('right',15),'more'):'')
}
function events(p,cap=30){
 const rows=p.events.map(ev=>`<div class="event"><b>${esc(ev.date)}</b><p>${linked(ev.text)}</p></div>`);
 const known=new Set();
 for(const [id,j,code,t] of p.milestones||[]){
  known.add(id);
  const v=VOLUMES[id];
  rows.push(`<div class="event">${btn('visit:'+id+':'+j+':0',esc(v.year+'　/　'+v.name+'　'+code)+icon('right',14),'more')}<p>${linked(t)}</p></div>`)
 }
 for(const [id,j,l]of p.appear){
  const v=VOLUMES[id];
  const text=p.roles[id]||'';
  if(known.has(id)||!text&&rows.length)continue;
  rows.push(`<div class="event">${btn('visit:'+id+':'+j+':'+l,esc(v.year+'　/　'+v.name)+icon('right',14),'more')}<p>${text?esc(text):'查看相关场景与署名台词'}</p></div>`)
 }
 return (cap===30?rows:rows.slice(0,cap)).join('')
}
function appearances(p){
 const links=[];
 for(const [id,rows] of Object.entries({...window.LONGFORM,75:window.RECAP})){
  rows.forEach((r,i)=>{
   if(r.cast.some(n=>who(n)===p))links.push([+id,i,r.title])
  })
 }
 links.sort((a,b)=>Number(b[0]===volumeId)-Number(a[0]===volumeId));
 const refs=links.map(([id,i,t])=>btn('toRecap:'+id+':'+i,esc(VOLUMES[id].name+'　/　'+t)+icon('right',15),'lineBtn')).join('');
 const other=p.appear.filter(a=>a[0]!==volumeId||p.mentioned||p.visual||!p.scenes.length);
 return (refs?'<details class="storyLinks" '+(links.length<=5?'open':'')+'><summary>相关回顾 · '+links.length+' 段</summary>'+refs+'</details>':'')+
 (p.scenes.length?'<h3>本篇出场</h3>':'')+p.scenes.map(j=>readButton(j,Math.max(0,stages[j].lines.findIndex(r=>who(r[0])===p)),esc(label(j))+icon('right'),'lineBtn')).join('')+
 (other.length?(p.visual?'<h3>关联场景</h3>':p.mentioned?'<h3>正文提及</h3>':'<h3>其他篇章</h3>'):'')+other.map(([id,j,l])=>btn('visit:'+id+':'+j+':'+l,esc(VOLUMES[id].name)+'　'+icon('right'),'lineBtn')).join('')+
 (!other.length&&!p.scenes.length&&!refs?'<p>本篇没有该人物独立署名的台词。</p>':'')
}
function recapPerson(n){
 const p=who(n);
 if(!p)return nameBtn(n);
 return btn('person:'+p.i,avatar(p)+'<span>'+esc(n)+'</span>','recapPerson',n===p.name?n:n+' · '+p.name)
}
function recapSource(i){
 const j=recap[i].stage, last=(recap[i+1]?.stage??stages.length)-1;
 const start=stages[j];
 return '对应原文　'+start.code+' '+start.title+(j===last?' · '+start.part:'　—　'+stages[last].code+' '+stages[last].title+' · '+stages[last].part)
}
cmd.toRecap=(id,i)=>{
 if(+id!==volumeId){location.href=libraryLink(+id)+'&page=recap&section='+(+i);return}
 if(isReader())cmd.exitRead();
 cmd.dismiss();
 storyTab='recap';
 if(screenName!=='home')go('home');else cmd.tab('recap');
 ($('sum'+i)||$('tabs')).scrollIntoView({block:'start'})
};
const dyn={};
function loadFile(path){
 if(!dyn[path])dyn[path]=new Promise((done,fail)=>{const s=document.createElement('script');s.onload=done;s.onerror=fail;s.src=path;document.head.append(s)});
 return dyn[path]
}
async function fetchProfile(p,k,body){
 body.textContent='正在打开本机档案…';
 try{
  await loadFile('dossiers/'+p.k+'.js');
  if(body===$('bioContent')&&panel.querySelector('.bioTabs .sel')?.dataset.do==='bio:'+p.i+':'+k&&RECORDS[p.k])cmd.bio(p.i,k)
 }catch{body.textContent='档案文件未找到，请检查离线包是否完整。'}
}
function overviewTools(brief){
 return '<div class="recapPath">'+btn('timeline',icon('left',14)+'时间轴','more')+'<span>'+esc(book.name)+'</span></div><div class="switchOverview">'+btn('tab:recap','连贯回顾',!brief?'active':'')+btn('sections','逐节梗概',brief?'active':'')+'</div>'
}
cmd.sections=()=>{shortRecap();$('tabs').scrollIntoView({block:'start'})};
function shortRecap(){
 const byScene=stages.map((s,i)=>{
  const bridge={
     '54-1':'埃内斯托教一名外地选手怎样收集、使用赛事标志物。客人夸他是个好人。目送客人离开，他想到还要替陈和林雨霞准备展示收藏的地方，低声重复了一遍那句夸奖。',
     '11-0':'从石棺中醒来的那一天起，博士逐一回忆与整合运动交锋的经历。那些战斗已经结束，博士却依然不记得自己与罗德岛共同度过的过去。',
     '12-0':'过场导读 · 罗德岛的队伍向伦蒂尼姆靠近。碎片大厦里的特雷西斯已经注意到了他们的行踪，城外的突袭即将开始。',
     '13-0':'过场导读 · 为了理解诸王之息为何牵动今天的伦蒂尼姆，故事将回到二十六年前，回到国王和贵族齐聚的坎伯兰公爵府。',
     '14-0':'过场导读 · 飞空艇的炮火改变了伦蒂尼姆的局势。接下来的战场在孤立的诺伯特区，公爵们与整合运动各有打算。',
     '16-37':'过场导读 · W与阿米娅迎来同特蕾西娅最后的对决。接下来，远离此地的萨卡兹也将感受到众魂的变化。'
    };
    let intro=isIF?i?book.end[i-1]:book.plot:s.intro||bridge[volumeId+'-'+i];
  if(!intro){
   const r=recap.find(r=>r.stage===i);
   if(r)intro=r.paragraphs[0];
  }
  if(!intro)return '';
  return `<section class="brief" id="sum${i}"><button data-do="read:novel:${i}:0" class="preview"><img src="${s.cover}" alt="" loading="lazy"></button>
  <div><small>${s.code}　/　${s.part}</small><h3>${esc(s.title)}</h3><p>${linked(intro)}</p>
  <div class="btnRow">${btn('read:novel:'+i+':0','阅读原文 '+icon('book',15),'more')+btn('read:vn:'+i+':0','观看演出 '+icon('play',12),'more')}</div></div></section>`
 }).join('');
 $('bodyText').innerHTML=(recap.length?overviewTools(true):'')+`<section class="recap short"><div class="meta">${esc(book.date)}　/　${esc(book.place)}</div>
 <h2>${esc(book.name)}</h2><div class="tags">${book.cast.map(t=>nameBtn(t[0])).join('　')}</div>
 <p>${linked(book.lead)}</p>${isIF?'':'<p>'+linked(book.plot)+'</p>'}
 ${!isIF&&book.end.length?'<details><summary>结局与影响 · 含剧透</summary>'+book.end.map(t=>'<p>'+linked(t)+'</p>').join('')+'</details>':''}
 <div class="castNotes">${book.cast.map(([n,t])=>`<div>${who(n)?btn('person:'+who(n).i,avatar(who(n))):''}<div>${nameBtn(n)}<br>${esc(t)}</div></div>`).join('')}</div></section>
 ${byScene?'<h2>'+(isIF?'独立分支':'分节梗概')+'</h2>'+byScene:''}`+endingNote()
}
let extraTab='';
const extraKinds=[...new Set(supplements.map(r=>r[0]))];
const loneEnding=supplements.findIndex(r=>r[0]==='结局档案'&&r[1]==='短暂光芒'&&r[3]==null);
function endingNote(){
 return loneEnding<0?'':'<div class="branchNote">'+btn('openExtra:'+volumeId+':'+loneEnding,'短暂光芒　/　阅读结局档案 '+icon('right',14),'more')+'<p>探索者留下了一条供后来者追寻的路径。这次推演的代价，只有一则结局档案作证。本地资料没有独立对白脚本。</p></div>'
}
function extraMarks(){try{return JSON.parse(localStorage.getItem("terra.supp.v1"))||{}}catch{return {}}}
function markLabel(i){return extraMarks()[volumeId+'-'+i]?'已收藏 · 移除':'收藏本条'}
cmd.saveExtra=i=>{
 let saved=extraMarks(),k=volumeId+'-'+i;
 if(saved[k])delete saved[k];else saved[k]=book.name+'　/　'+supplements[i][1];
 try{localStorage.setItem("terra.supp.v1",JSON.stringify(saved));$('pin'+i).textContent=markLabel(i)}catch{toast('当前设备无法保存收藏')}
};
function extraShelf(){
 let rows=Object.entries(extraMarks()).reverse();
 return rows.length?'<h2>补充档案收藏</h2>'+rows.map(([k,t])=>btn('openExtra:'+k.replace('-',':'),esc(t),'lineBtn')).join(''):''
}
function fillExtra(el){
 const i=Number(el.dataset.entry),[type,title,text,j,source]=supplements[i];
 if(el.children.length>1)return;
 el.insertAdjacentHTML('beforeend','<div class="recordText">'+recordLinks(text)+'</div>'+
 (i===loneEnding?'<p class="muted">本结局仅收录档案文字。没有独立对白脚本。</p>':'')+
 (source?'<small class="srcPath">'+esc(source)+'</small>':'')+'<div class="btnRow">'+
 (j!=null?btn('read:novel:'+j+':0','阅读对应结局','secondary'):'')+
 '<button class="secondary" id="pin'+i+'" data-do="saveExtra:'+i+'">'+markLabel(i)+'</button>'+btn('scroll:top','返回目录','more')+'</div>')
}
function extras(){
 extraTab=extraKinds.includes(extraTab)?extraTab:extraKinds[0];
 $('bodyText').innerHTML='<div class="extraTabs">'+extraKinds.map((n,i)=>btn('extra:'+i,esc(n)+' <small>'+supplements.filter(a=>a[0]===n).length+'</small>',extraTab===n?'lit':'')).join('')+'</div>'+
 (extraTab==='探索事件'?'<p class="muted">同名事件的不同发展按资料表归在一起，各段可能互斥。</p>':'')+
 '<label class="field extraField"><input type="search" id="suppFind" placeholder="在本篇补充档案中搜索" aria-label="搜索本篇补充档案"></label><div id="extraItems"></div>';
 const input=$('suppFind'),box=$('extraItems');
 function filter(){
  const query=input.value.trim().toLowerCase();
  box.innerHTML=supplements.map(([type,title,text],i)=>(query?!(type+title+text).toLowerCase().includes(query):type!==extraTab)?'':'<details class="supp" id="extra'+i+'" data-entry="'+i+'"><summary>'+(query?'<small>'+esc(type)+'　/　</small>':'')+esc(title)+'</summary></details>').join('')||'<p class="muted">未找到匹配的补充档案。</p>'
 }
 box.addEventListener('toggle',e=>{if(e.target.open)fillExtra(e.target)},true);
 input.oninput=filter;filter()
}
cmd.extra=i=>{extraTab=extraKinds[+i];extras()};
cmd.openExtra=(id,i)=>{
 if(+id!==volumeId){location.href=libraryLink(+id)+'&page=supp&entry='+(+i);return}
 if(!supplements[i])return;
 if(isReader())cmd.exitRead();
 cmd.dismiss();extraTab=supplements[i][0];storyTab='supp';
 if(screenName!=='home')go('home');else cmd.tab('supp');
 let el=$('extra'+i);fillExtra(el);el.open=true;el.scrollIntoView({block:'start'})
};
function recentBooks(){
 let rows=[],recent=[];
 for(const id of Object.keys(VOLUMES)){
  let data;
  try{data=JSON.parse(localStorage.getItem(storeID(id)))}catch{}
  if(!data||!data.last)continue;
  const b=VOLUMES[id],{s,l}=data.last;
  recent.push(btn('visit:'+id+':'+s+':'+l,esc(b.name)+'　·　第 '+(s+1)+' 节　第 '+(l+1)+' 句','lineBtn'));
  if(+id!==volumeId)for(const k of data.marks||[]){
   const [s,l]=k.split('-').map(Number);
   rows.push(btn('visit:'+id+':'+s+':'+l,esc(b.name)+'　·　第 '+(s+1)+' 节　第 '+(l+1)+' 句','lineBtn'))
  }
 }
 return extraShelf()+'<h2>跨篇阅读进度</h2>'+(recent.join('')||'<p class="muted">阅读任一篇后即可在这里接续。</p>')+(rows.length?'<h2>其他篇章书签</h2>'+rows.join(''):'')
}
window.SEARCHTEXT=[];
window.CATALOGUE={};
let seq=0;
cmd.recordHit=async(i,k,j)=>{
 const p=people[i];cmd.person(i);
 if(+k===2)return;
 const body=$('bioContent');
 try{
  if(+k===6)await loadFile('modules.js');
  else if(p.k)await loadFile('dossiers/'+p.k+'.js');
  if(body!==$('bioContent'))return;
  cmd.bio(i,k);const node=body.querySelectorAll('details')[+j];
  if(node){node.open=true;node.scrollIntoView({block:'start'})}
 }catch{body.textContent='本机档案未能载入，请检查文件是否齐全。'}
};
cmd.global=async()=>{
 let text=$('query')?.value||'',scope=0;
 const names=['剧情原文','连贯回顾','人物资料','人物档案','干员密录','补充档案','干员模组'];
 openPane('跨篇全文检索','<label class="field">'+icon('search')+'<input id="qAll" autocomplete="off" type="search" placeholder="输入台词、关键词或人名" value="'+esc(text)+'"></label><div class="extraTabs scopeTabs">'+names.map((n,i)=>'<button data-scope="'+i+'" class="'+(!i?'lit':'')+'">'+n+'</button>').join('')+'</div><div id="entries" aria-live="polite"></div>');
 const field=$('qAll'),box=$('entries');field.focus();
 let timer;
 async function find(){
  const key=field.value.trim().toLowerCase(),id=++seq,kind=scope;
  if(!key){box.innerHTML='<p class="muted">当前范围为「'+names[kind]+'」。点击结果可直接打开对应内容。</p>';return}
  let results=[],offset=0;
  function snippet(s){
   const a=s.toLowerCase().indexOf(key),start=Math.max(a-32,0),end=Math.min(s.length,Math.max(94,a+key.length+50));
   return (start?'…':'')+(a<0?esc(s.slice(start,end)):esc(s.slice(start,a))+'<mark>'+esc(s.slice(a,a+key.length))+'</mark>'+esc(s.slice(a+key.length,end)))+(end<s.length?'…':'')
  }
  function show(){
   const total=results.length;
   box.innerHTML='<p class="muted">找到 '+total+' 条'+(total>60?'　·　'+(offset+1)+'–'+Math.min(total,offset+60):'')+'</p>'+
    results.slice(offset,offset+60).map(([action,t,s])=>btn(action,'<small>'+snippet(t)+'</small><span>'+snippet(s)+'</span>','result')).join('')+
    '<div class="btnRow">'+(offset?'<button class="secondary" data-next="-60">上一页</button>':'')+(offset+60<total?'<button class="secondary" data-next="60">下一页</button>':'')+'</div>';
   box.querySelectorAll('[data-next]').forEach(b=>b.onclick=()=>{offset+=+b.dataset.next;show();panel.scrollTop=0})
  }
  try{
   box.innerHTML='<p class="muted">正在读取本机索引…</p>';
   if(!kind){
    for(let i=0;i<12;i++){
     await loadFile('search/'+i+'.js');
     if(id!==seq||!panel.open)return;
     for(const [v,items]of SEARCHTEXT[i]){
      items.forEach(([title,lines],j)=>lines.forEach((line,l)=>{
       if(line.toLowerCase().includes(key))results.push(['visit:'+v+':'+j+':'+l,VOLUMES[v].name+'　/　'+title+' · '+(l+1),line])
      }))
     }
     box.textContent='检索中… '+(i+1)+' / 12';
     await new Promise(resolve=>setTimeout(resolve,1))
    }
   }else{
    await loadFile('search/scope'+kind+'.js');
    if(id!==seq||!panel.open)return;
    for(const [v,j,title,s]of CATALOGUE[kind]){
     const chapter=kind===1||kind===5,t=(chapter?VOLUMES[v].name+'　/　':'')+title;
     if(!t.toLowerCase().includes(key)&&!s.toLowerCase().includes(key))continue;
     const action=chapter?(kind===1?'toRecap:':'openExtra:')+v+':'+j:'recordHit:'+v+':'+kind+':'+j;
     results.push([action,t,s])
    }
   }
   if(id===seq)show()
  }catch(e){if(id===seq)box.textContent='无法加载检索索引，请检查本机离线包。'}
 }
 field.oninput=()=>{seq++;clearTimeout(timer);timer=setTimeout(find,260)};
 const tabs=panel.querySelectorAll('[data-scope]');
 tabs.forEach(b=>b.onclick=()=>{scope=+b.dataset.scope;tabs.forEach(x=>x.classList.toggle('lit',x===b));clearTimeout(timer);find()});find()
};
let initial=args.get('page')||'home';
if(initial==='cast')selectedGroup=4;
if(initial==='shelf'||initial==='cast')go(initial);
else{
 if(initial==='recap')storyTab='recap';
 go('home');
 if(initial==='recap'){
  const target=args.has('section')?$('sum'+Number(args.get('section'))):null;
  (target||$('tabs')).scrollIntoView({block:'start'})
 }else if(initial==='supp'){if(args.has('entry')&&supplements[+args.get('entry')])cmd.openExtra(volumeId,+args.get('entry'));else{cmd.tab('supp');$('tabs').scrollIntoView()}}else if(args.has('person')&&who(args.get('person')))cmd.person(who(args.get('person')).i);
 else if(initial==='global')cmd.global();
 else if(initial==='resume'&&prefs.last)cmd.read(prefs.mode,prefs.last.s,prefs.last.l);
 else if(args.has('s'))cmd.read(args.get('mode')==='vn'?'vn':'novel',clamp(+args.get('s')||0,0,stages.length-1),+args.get('l')||0)
}
try{if(!['global','cast','shelf'].includes(initial)){const data=state();data.history=[volumeId,...data.history.filter(x=>x!==volumeId)];localStorage.setItem('terra-v1',JSON.stringify(data))}}catch{}

