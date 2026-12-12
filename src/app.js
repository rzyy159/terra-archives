'use strict';
const $=id=>document.getElementById(id), modal=$('modal'), input=$('query');
const paths={
time:'M4 6h5m4 0h7M4 18h7m4 0h5M4 12h2m4 0h10M11 4l2 2-2 2-2-2zM8 10l2 2-2 2-2-2zM13 16l2 2-2 2-2-2z',
bookmark:'M6 3h12v18l-6-4-6 4z',history:'M3 11a9 9 0 1 1 2 7M3 5v6h6m3-4v6l4 2',
search:'M17 17l5 5M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0',
info:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M12 11v6m0-10v.5',
left:'M15 5l-7 7 7 7',right:'M9 5l7 7-7 7',up:'M5 11l7-7 7 7M12 4v16',
all:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
book:'M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14',
diamond:'M12 2l10 10-10 10L2 12zM12 8l4 4-4 4-4-4z',
layers:'M12 2L2 8l10 6 10-6zM2 12l10 6 10-6M2 16l10 6 10-6',
branch:'M5 3h4v4H5zM15 3h4v4h-4zM5 17h4v4H5zM7 7v10m0-2c0-4 10-1 10-8',
tune:'M3 7h4m4 0h10M3 17h10m4 0h4M7 5h4v4H7zm6 10h4v4h-4z',
asc:'M7 3v18l-4-4m4 4 4-4M13 5h8m-8 5h6m-6 5h4',desc:'M7 21V3L3 7m4-4 4 4m2 12h8m-8-5h6m-6-5h4',
rail:'M6 3v5m0 4v9M4 8h4v4H4zM12 5h9m-9 7h9m-9 7h9',
pin:'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
user:'M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0M4 21v-2a8 6 0 0 1 16 0v2',
close:'M5 5l14 14M19 5 5 19',check:'M4 12l5 5L20 6'
};
const icon=(n,w=18)=>'<svg width="'+w+'" height="'+w+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+paths[n]+'"/></svg>';
document.querySelectorAll('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon,el.className==='info'?20:18));
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const wiki=s=>'https://prts.wiki/w/'+encodeURI(s).replaceAll('?','%3F');
const anchor=(text,path)=>'<a target="_blank" rel="noopener noreferrer" href="'+esc(wiki(path))+'">'+esc(text)+' ↗</a>';
const find=id=>items.find(e=>e.id===id);
const cats=['全部','主线','活动','故事集','集成战略'],modes=['剧情时间轴','我的收藏','阅读记录'];
const colors=['','#46d9ff','#ffb256','#7dddaf','#bc9afe'];
let mode=0,cat=0,reverse=false,series='',readFilter='',current=[],active=null,slide=0;
let prefs={stars:[],read:[],history:[]},persistent=true;
try{Object.assign(prefs,JSON.parse(localStorage.getItem('terra-v1')||'{}'))}catch{persistent=false}
function save(){try{localStorage.setItem('terra-v1',JSON.stringify(prefs))}catch{persistent=false}}
const src=f=>images[f];
function banner(delta){
 slide=(slide+delta+3)%3;
 $('picture').style.backgroundImage='url("'+src(heroes[slide])+'")';
 $('picture').style.backgroundPosition=slide===0?'50% 8%':'50% 50%';
 $('dots').innerHTML=heroes.map((_,i)=>'<button class="'+(slide===i?'on':'')+'" aria-label="第 '+(i+1)+' 张封面" onclick="banner('+(i-slide)+')"></button>').join('');
}
banner(0);
$('stats').innerHTML=['主线章节','活动篇章','故事集','集成战略'].map((s,i)=>'<span><strong>'+String(items.filter(e=>e.cat===cats[i+1]).length).padStart(2,'0')+'</strong>'+s+'</span>').join('<em></em>');
function clearFilters(){cat=0;series='';readFilter='';input.value='';reverse=false}
function reset(){mode=0;clearFilters();render();window.scrollTo(0,0)}
function goMode(i){mode=i;clearFilters();render();window.scrollTo(0,0)}
function toList(){if($('controls').offsetTop<window.scrollY)window.scrollTo(0,$('controls').offsetTop)}
function setCat(i){cat=i;render();toList()}
function reverseOrder(){reverse=!reverse;render();toList()}
const chapterNames='序 一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六 十七'.split(' ');
const searchMap=new Map(items.map(e=>[e.id,[e.name,e.date,e.year,e.place,e.series,e.cat,e.label,...e.cast.flat(),e.lead,e.plot,...e.end,...e.links.map(x=>x[0]),e.cat==='集成战略'?'IF 肉鸽 IS'+(e.id-31):e.id<20?'第'+(e.id-2)+'章 EP'+(e.id-2)+' EP'+String(e.id-2).padStart(2,'0')+' 第'+chapterNames[e.id-2]+'章':''].join(' ').toLowerCase()]));
function matches(e){
 const q=input.value.trim().toLowerCase().split(/\s+/);
 return (!cat||e.cat===cats[cat])&&(!series||series===e.series)&&(!readFilter||prefs.read.includes(e.id)===(readFilter==='yes'))&&q.every(w=>searchMap.get(e.id).includes(w));
}
input.oninput=()=>{render();toList()};
document.addEventListener('keydown',ev=>{if(ev.key==='/'&&!modal.open&&document.activeElement!==input){ev.preventDefault();input.focus()}});
function tags(e){return '<div class="tags" style="--tag:'+colors[cats.indexOf(e.cat)]+'"><b>'+e.cat+(e.label?' · '+e.label:'')+'</b><span>'+e.date+'</span>'+(prefs.read.includes(e.id)?'<small class="read">✓ 已读</small>':'')+'</div>'}
function starBtn(e,inside=false){
 const yes=prefs.stars.includes(e.id),title=yes?'取消收藏':'收藏';
 return '<button class="'+(inside?'secondary':'mark')+(yes?' saved':'')+'" onclick="star('+e.id+')" aria-label="'+title+esc(e.name)+'" aria-pressed="'+yes+'" title="'+title+'">'+icon('bookmark',19)+(inside?(yes?'已收藏':'收藏'):'')+'</button>'
}
function card(e){return '<article class="card"><div class="art"><img loading="lazy" alt="" src="'+src(e.art)+'"><small>'+ (e.id<20?'EPISODE / '+String(e.id-2).padStart(2,'0'):e.cat==='集成战略'?'IS / '+e.date.slice(-2):'// '+e.series)+'</small></div><div class="copy">'+tags(e)+'<h3><button onclick="openStory('+e.id+')">'+esc(e.name)+'</button></h3><p>'+e.lead+'</p><div class="meta"><span>'+icon('pin')+e.place+'</span><span>'+icon('user')+e.cast.slice(0,3).map(c=>c[0]).join('、')+'</span></div></div>'+starBtn(e)+'<span class="next">'+icon('right',22)+'</span></article>'}
const english={'前史':'PROLOGUE','未定年':'UNDATED','集成战略':'INTEGRATED STRATEGIES','最近阅读':'HISTORY'};
let lastYear='';
function render(){
 $('nav').innerHTML=modes.map((s,i)=>'<button class="'+(mode===i?'on':'')+'" onclick="goMode('+i+')" aria-pressed="'+(mode===i)+'">'+icon(['time','bookmark','history'][i])+s+'</button>').join('');
 $('cats').innerHTML=cats.map((s,i)=>'<button class="'+(cat===i?'on':'')+'" onclick="setCat('+i+')" aria-pressed="'+(cat===i)+'">'+icon(['all','book','diamond','layers','branch'][i])+s+'</button>').join('');
 $('sort').innerHTML=icon(reverse?'desc':'asc')+'<span>'+(mode===2?(reverse?'最早阅读':'最近阅读'):(reverse?'时间倒序':'时间正序'))+'</span>';
 $('sort').title=reverse?'改为正序':'切换顺序';$('sort').setAttribute('aria-label',$('sort').textContent);
 $('filter').classList.toggle('active',!!(series||readFilter));$('filter').setAttribute('aria-label','筛选');
 current=(mode===2?prefs.history.map(find).filter(Boolean):items.filter(e=>!mode||prefs.stars.includes(e.id))).filter(matches);
 if(reverse && mode===2)current.reverse();
 else if(reverse){
   const fixed=e=>['未定年','集成战略'].includes(e.year);
   current=[...current.filter(e=>!fixed(e)).reverse(), ...current.filter(fixed)];
 }
 const groups=new Map();
 current.forEach(e=>{const y=mode===2?'最近阅读':e.year;if(!groups.has(y))groups.set(y,[]);groups.get(y).push(e)});
 $('years').innerHTML=[...groups].map(([y,a],i)=>'<button class="'+(english[y]?'zh':'')+'" onclick="jump('+i+')">'+y+'<small>'+a.length+'</small></button>').join('');
 $('list').innerHTML=[...groups].map(([y,a],i)=>'<section class="yearBlock" id="year'+i+'"><h2 class="yearHead">'+y+'<small>'+(english[y]||'TERRA')+'</small><span>'+a.length+' 篇</span></h2><div class="trail">'+a.map(card).join('')+'</div></section>').join('')||'<div class="empty">'+(mode===1&&!prefs.stars.length?'点击篇章右上角的书签，即可收藏。':mode===2&&!prefs.history.length?'打开一篇故事后，阅读记录会出现在这里。':'没有符合条件的篇章，试试其他人物或地点。')+'<br><button class="primary" onclick="reset()">查看全部篇章</button></div>';
 $('status').innerHTML=(mode||cat||input.value||series||readFilter)?'<span>'+[modes[mode],cats[cat],input.value.trim()?'“'+esc(input.value.trim())+'”':'',series,readFilter?(readFilter==='yes'?'已读':'未读'):'',current.length+' 篇'].filter(Boolean).join('　/　')+'</span><button onclick="reset()">重置</button>':'';
 lastYear=-1;track();
}
function jump(i){$('year'+i).scrollIntoView({behavior:'smooth'})}
function track(){let n=0;document.querySelectorAll('.yearBlock').forEach((el,i)=>{if(el.getBoundingClientRect().top<=150)n=i});if(n!==lastYear){lastYear=n;document.querySelectorAll('#years button').forEach((b,i)=>b.classList.toggle('on',i===n))}}
window.addEventListener('scroll',track,{passive:true});
function toggle(k,id){const a=prefs[k];if(a.includes(id))a.splice(a.indexOf(id),1);else a.unshift(id);save()}
function star(id){
 toggle('stars',id);
 if(modal.open)actions(find(id));else render();
}
function markRead(id){toggle('read',id);actions(find(id))}
function actions(e){const done=prefs.read.includes(e.id);$('actions').innerHTML='<button class="primary" onclick="markRead('+e.id+')">'+icon('check')+(done?'已读 · 撤销':'标记已读')+'</button>'+starBtn(e,true)+(persistent?'':'<small>本次浏览有效</small>')}
function show(title,html){
 modal.innerHTML='<div class="dlgbar"><b>'+title+'</b><button aria-label="关闭" onclick="modal.close()">'+icon('close',23)+'</button></div>'+html;
 if(!modal.open)modal.showModal();modal.scrollTop=0
}
modal.addEventListener('click',ev=>{if(ev.target===modal){let b=modal.getBoundingClientRect();if(ev.clientX<b.left||ev.clientX>b.right||ev.clientY<b.top||ev.clientY>b.bottom)modal.close()}});
modal.onclose=()=>{if(active!==null){active=null;render()}};
function lookup(id,i){const s=find(id).cast[i][0];modal.close();clearFilters();mode=0;input.value=s;render();$('controls').scrollIntoView()}
function openStory(id){
 let e=find(id);if(!e)return;
 active=id;prefs.history=[id,...prefs.history.filter(n=>n!==id)];save();
 const threads=[[75,45,106,2,16,17,84,19,41],[42,53,59,34,76,81,96],[100,50,57,65,112,73,82,117,37,91],[103,33,85],[102,93,18,19,97],[11,64,15,83,79],[45,75,115,36],[49,61,67,89],[47,32,62],[119,38],[113,35],[48,107,55,110],[58,68,71,84]];
 const rails=threads.filter(row=>row.includes(id)).flat();
 let related=[...new Set([...rails,...items.filter(x=>x.series===e.series).map(x=>x.id)])].filter(n=>n!==id).map(find);
 const ix=current.indexOf(e),prev=current[ix-1],next=ix>=0?current[ix+1]:null;
 const is=e.cat==='集成战略';
 const detail=is?'<h3>分支结局 · '+e.end.length+'</h3><p class="tiny">各条路线独立展开，包含可能性、梦境或故事内的世界。</p>'+e.end.map((text,i)=>'<details class="branch"><summary><small>END / 0'+(i+1)+'</small>'+e.links[i+1][0]+'</summary><p>'+text+'</p>'+anchor('阅读结局原文',e.links[i+1][1])+'</details>').join(''):'<details><summary>结局与影响　·　展开含剧透</summary><p>'+e.end[0]+'</p></details>';
 show('TERRA　/　'+e.series,'<div class="scene" style="background-image:linear-gradient(0deg,#0b111bee,transparent 90%),url('+src(e.art)+')">'+tags(e)+'<h2>'+esc(e.name)+'</h2><p>'+icon('pin',16)+' '+e.place+'</p></div><div class="content"><div class="detailActions" id="actions"></div><h3>主要剧情</h3><p>'+e.lead+'</p><p>'+e.plot+'</p>'+detail+
 '<h3>关键人物</h3>'+e.cast.map(([name,intro],i)=>'<div class="person"><button title="查找相关篇章" onclick="lookup('+id+','+i+')">'+name+'</button><span>'+intro+'</span></div>').join('')+
 '<h3>剧情原文</h3><details><summary>PRTS 分节阅读　/　'+e.links.length+' 节</summary><div class="links">'+e.links.map(([n,p])=>anchor(n,p)).join('')+'</div></details>'+
 (related.length?'<h3>关联篇章 · '+e.series+'</h3><div class="related">'+related.map(o=>'<button onclick="openStory('+o.id+')">'+esc(o.name)+'　›</button>').join('')+'</div>':'')+
 '<p class="tiny">'+(e.illustration?'本篇使用关联场景示意。':'')+anchor('插图来源','文件:'+e.art)+'　'+anchor('泰拉年表','泰拉年表'+(is?'/平行时间线':''))+'　'+anchor('剧情索引','剧情一览')+'</p>'+
 '<div class="row">'+(prev?'<button onclick="openStory('+prev.id+')">‹ '+esc(prev.name)+'</button>':'<span></span>')+(next?'<button onclick="openStory('+next.id+')">'+esc(next.name)+' ›</button>':'')+'</div></div>');
 actions(e);
}
function filterBox(){
 show('FILTER　/　筛选篇章','<div class="content"><label class="field">故事系列<select id="series"><option value="">全部系列</option>'+[...new Set(items.map(e=>e.series))].sort((a,b)=>a.localeCompare(b,'zh')).map(s=>'<option '+(s===series?'selected':'')+'>'+s+'</option>').join('')+'</select></label><label class="field">阅读状态<select id="read"><option value="">全部状态</option><option value="yes">已读</option><option value="no">未读</option></select></label><div class="row"><button onclick="series=readFilter=\'\';modal.close();render();toList()">清除筛选</button><button class="primary" id="apply">应用筛选</button></div></div>');
 $('read').value=readFilter;$('apply').onclick=()=>{series=$('series').value;readFilter=$('read').value;modal.close();render();toList()}
}
function about(){
 show('ABOUT　/　档案说明','<div class="content"><h3>如何补剧情</h3><p>想从博士苏醒开始，选择「主线」。前史里的《巴别塔》会揭露后期谜底，建议读完第十三章再看。卡片只展示开端，详情与插图含剧透。点击人物名可查找相关篇章。</p><h3>时间与范围</h3><p>参考国服 PRTS，整理于 2026 年 12 月 12 日。范围包括序章至第 17 章《相变临界》、活动《星星不愿入睡》及第七期集成战略。收录主线、支线、故事集、集成战略及部分玩法和四月番外。干员密录、模组与联动外部作品未逐条收录。</p><p>按主要事件或最早重要回忆归档，跨年只列一次。同年内部分顺序为阅读建议。倒序仅翻转有纪年的篇章，未定年与集成战略仍附在末尾。约年表示推定，未定年集中放置无法可靠定位或跨越多个时期的故事。联动不作定年依据，集成战略按主题顺序独立列出，各结局不默认发生于主世界。</p><h3>资料来源</h3><p>'+[['剧情一览','剧情一览'],['情报处理室','情报处理室'],['泰拉年表','泰拉年表'],['平行时间线','泰拉年表/平行时间线'],['主线回想','关卡一览/主题曲/回想'],['曲谱回想','关卡一览/曲谱/回想']].map(x=>anchor(...x)).join('　')+'</p><p class="tiny">非官方同人整理，摘要为重新撰写。游戏、角色与插图版权归鹰角网络及相应权利人所有，剧情插图来自 PRTS。部分卡片采用同系列场景示意。原文与图源链接需要联网。</p><p class="tiny">收藏、已读和最近打开的篇章仅存于当前浏览器。更换浏览器、文件位置或清理数据可能导致记录不可见。</p></div>')
}
render();
