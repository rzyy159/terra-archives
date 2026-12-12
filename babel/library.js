let bannerIndex=0,selectedGroup=0,storyTab='directory';
const banners=['49_i21_1','49_i07','49_i10_1','49_i17'];
const panels={home:'章节档案',cast:'人物资料库',media:'音乐与画廊',shelf:'我的记录'};
function header(){
 mast.innerHTML=`<div class="wrap top">
 ${btn('go:home',`<img src="seal.svg" width="46" height="44" alt=""><span>泰拉档案馆<small>TERRA ARCHIVES</small></span>`,'brand')}
 <nav>${Object.entries(panels).map(([key,text])=>btn('go:'+key,text,key===screenName?'sel':'')).join('')}</nav>
 <div class="tools">${btn('search',icon('search')+'<span>搜索</span>','find','搜索原文与人物')+ib('sound','mute','开启配乐')+ib('info','info','档案说明')}</div></div>`;
}
function go(name){
 setScreen(name);header();
 if(name==='home')home();
 if(name==='cast')castPage();
 if(name==='media')mediaPage();
 if(name==='shelf')shelf();
 adjustMusic();
}
cmd.go=go;
function home(){
 const {s,l,done}=showProgress(),resume=!!prefs.last;
 main.innerHTML=`<div class="hero" id="hero">
 <div class="sky" id="sky"></div><div class="measure"></div>
 <div class="wrap heroBody">
 <div class="breadcrumb"><a href="timeline.html">${icon('rail',17)}泰拉编年史</a>${icon('right',13)}前史${icon('right',13)}插曲</div>
 <div class="edition"><span></span> INTERMEZZI　 /　 BB</div>
 <h1>巴别塔<small>BABEL</small></h1>
 <div class="when">${icon('time',17)}1030 — 1094　 <i></i>　${icon('pin',17)}卡兹戴尔 · 罗德岛舰</div>
 <p>在成为罗德岛之前，他们曾以巴别塔为名。<br>一对兄妹，一位从石棺中醒来的博士，和一个想让故事有好结局的孩子。</p>
 <div class="launch">${btn('read:novel:'+s+':'+l,icon('book',21)+(resume?'继续阅读':'小说阅读'),'start')+btn('read:vn:'+s+':'+l,icon('play',17)+(resume?'继续演出':'剧情演出'),'perform')}</div>
 ${resume?`<div class="resume">${label(s)} · 第 ${l+1} 句</div>`:''}
 <div class="slider">${ib('banner:-1','left','上一张插图')}<span><b id="slide">01</b>　/　04</span>${ib('banner:1','right','下一张插图')}</div>
 </div></div>
 <div class="wrap layout">
 <div class="feed"><div class="tabs" id="tabs"></div><div id="bodyText"></div></div>
 <aside><div class="boxHead"><h2>登场人物</h2>${btn('go:cast','全部 '+people.length+icon('right',15),'more')}</div>
 <div class="mugs">${people.slice(0,8).map(mug).join('')}</div>
 <div class="songTile"><div class="coverDisk">${icon('music',24)}</div><div><small>BABEL　/　章节配乐</small><strong data-now></strong></div>${btn('sound','','ib','开启配乐')}</div>
 <div class="boxHead"><h2>剧情插图</h2>${btn('go:media','画廊 '+icon('right',15),'more')}</div>
 <div class="thumbs">${['49_i07','49_i10_1','49_i02','49_i22'].map(picThumb).join('')}</div>
 </aside>
 </div>`;
 cmd.banner(0);cmd.tab(storyTab)
}
cmd.banner=d=>{
 bannerIndex=(bannerIndex+Number(d)+banners.length)%banners.length;
 $('sky').style.backgroundImage='url(cg/'+banners[bannerIndex]+'.webp)';
 $('hero').classList.toggle('alt',bannerIndex!==0);
 $('slide').textContent=pad(bannerIndex+1);
};
cmd.tab=type=>{
 storyTab=type;
 $('tabs').innerHTML=btn('tab:directory',icon('menu')+'章节目录 <small>23</small>',type==='directory'?'sel':'')+btn('tab:recap',icon('file')+'剧情概述',type==='recap'?'sel':'')+`<span class="tabHint">${type==='recap'?'12 段 · 约 6500 字':'已读 '+prefs.read.length+' / 23'}</span>`;
 if(type==='recap'){
  $('bodyText').innerHTML=`<div class="recapNav">${recap.map((r,i)=>btn('scroll:'+i,pad(i+1)+'　'+r.title)).join('')}</div>`+
  recap.map((r,i)=>`<section class="recap" id="sum${i}"><div class="meta">${r.date}　 /　${r.place}</div><h2>${r.title}</h2>
  <div class="tags">${r.cast.map(nameBtn).join('　')}</div>${r.paragraphs.map((t,j)=>(j===1?`<img loading="lazy" class="storyArt" src="${cover(r.stage)}" alt="${r.title}">`:'')+`<p>${linked(t)}</p>`).join('')}
  <div class="btnRow">${btn('read:novel:'+r.stage+':0','阅读原文 '+icon('book'),'secondary')+btn('read:vn:'+r.stage+':0','观看演出 '+icon('play',14),'secondary')+btn('scroll:top','返回目录','more')}</div></section>`).join('');
  return
 }
 $('bodyText').innerHTML=stages.map((s,i)=>`<div class="stageRow">
 ${btn(`read:${prefs.mode}:${i}`,`<div class="still"><img loading="lazy" src="${cover(i)}" alt=""><b>${pad(i+1)}</b></div>
 <div class="stageName"><small>${s.code}</small><h3>${s.title}</h3></div>
 <span class="part ${s.part==='幕间'?'inter':''}">${s.part}</span><span class="stamp">${prefs.read.includes(i)?'✓ 已读':prefs.positions[i]!=null?'读至 '+(prefs.positions[i]+1)+' 句':s.lines.length+' 句'}</span>`,'openStage')}
 <div class="modeButtons">${ib('read:novel:'+i,'book','小说阅读 · '+label(i))+ib('read:vn:'+i,'play','剧情演出 · '+label(i))}</div></div>`).join('')
};
cmd.scroll=i=>$(i==='top'?'tabs':'sum'+i).scrollIntoView({behavior:'smooth'});
function pageTitle(title,sub){
 return `<div class="sectionTitle"><small>BB　//　${sub}</small><h1>${title}</h1>${btn('go:home','返回巴别塔 '+icon('arrow'),'more')}</div>`
}
const groupNames=['全部人物','干员','其他人物','剧情配角'];
function castPage(){
 main.innerHTML=`<div class="wrap subpage">${pageTitle('人物资料库','CHARACTER FILES')}
 <div class="filterRow">${groupNames.map((x,i)=>btn('group:'+i,x,i===selectedGroup?'sel':'')).join('')}<label class="field">${icon('search')}<input type="search" id="roleSearch" placeholder="查找姓名、别名、阵营"></label></div>
 <section id="castGrid"></section></div>`;
 $('roleSearch').oninput=filterCast;filterCast()
}
cmd.group=i=>{selectedGroup=+i;castPage()};
const sideRoles=new Map();
for(const [s,stage] of stages.entries())for(const [j,row] of stage.lines.entries()){
 const name=row[0];if(!name||who(name)||name.includes('？'))continue;
 if(name==='伊内丝&W')continue;
 if(!sideRoles.has(name))sideRoles.set(name,{name,i:sideRoles.size,counts:{},hits:new Map()});
 const o=sideRoles.get(name),f=frames[s][j],ids=[...new Set(Object.values(f[2]))],id=f[2][f[3]]??(ids.length===1?ids[0]:null);
 if(!o.still)o.still=(f[1]?'cg/'+f[1]:'bg/'+f[0])+'.webp';
 if(id!=null)o.counts[id]=(o.counts[id]||0)+1;
 if(!o.hits.has(s))o.hits.set(s,j)
}
const supporting=Array.from(sideRoles.values()).map((n,i)=>({...n,i,id:Object.keys(n.counts).sort((a,b)=>n.counts[b]-n.counts[a])[0]}));
const roleArt=n=>n.id!=null?actor(n.id):`<img class="sceneOnly" alt="出场场景" src="${n.still}">`;
function filterCast(){
 let q=$('roleSearch').value.trim().toLowerCase();
 const filter=p=>[p.name,...p.aliases,p.group,p.role,p.origin].join(' ').toLowerCase().includes(q);
 const list=people.filter(p=>filter(p)&&(!selectedGroup||(selectedGroup===1&&p.isOperator)||(selectedGroup===2&&!p.isOperator)));
 let html=list.map(p=>btn('person:'+p.i,avatar(p)+`<div><h3>${p.name}</h3><small>${esc(p.role)}</small></div>`,'personCard')).join('');
 if(selectedGroup===3||(!selectedGroup&&q))html+=supporting.filter(n=>n.name.toLowerCase().includes(q)).map(n=>btn('minor:'+n.i,`<div class="miniActor">${roleArt(n)}</div><div><h3>${esc(n.name)}</h3><small>${n.id!=null?'剧情称谓':'场景配图'} · ${n.hits.size} 节</small></div>`,'personCard')).join('');
 $('castGrid').innerHTML=html||'<p class="empty">没有找到相关人物。</p>'
}
cmd.minor=i=>{
 const n=supporting[i];stackPane();
 openPane('剧情配角　/　'+n.name,`<div class="smallRole">${roleArt(n)}</div><p class="muted">按台词署名汇集，称谓可能指向多个人。${n.id!=null?'立绘取自相应场景。':'未找到独立立绘，上图为首次发言时的场景。'}</p>`+Array.from(n.hits).map(([s,l])=>readButton(s,l,label(s),'lineBtn')).join(''),'compact')
};
cmd.person=(index,stack=true)=>{
 const p=people[index];
 if(stack)stackPane();
 openPane('人物档案　/　'+p.name,`<div class="bioHead"><img class="portrait" src="${p.portrait}" alt="${p.name}"><div>
 <small>${p.isOperator?'OPERATOR':'CHARACTER'}　//　${esc(p.group)}</small><h2>${esc(p.name)}</h2><p>${esc(p.role)}</p>
 <div>${esc(p.race)}　/　${esc(p.origin)}</div>
 ${p.aliases.length?`<span>${p.aliases.map(esc).join('　·　')}</span>`:''}</div></div>
 <div class="bioTabs">${['人物生平','重大事件','人物关系',p.files.length?'档案 '+p.files.length:'',p.records.length?'密录 '+p.records.length:'','关联剧情'].map((text,n)=>text?btn('bio:'+index+':'+n,text):'').join('')}</div><div id="bioContent"></div>
 <div class="refs"><a href="${esc(p.source)}" target="_blank" rel="noopener">资料来源 ↗</a></div>`,'bio');
 cmd.bio(index,0)
};
cmd.bio=(i,k)=>{
 const p=people[i];k=+k;
 const body=$('bioContent');
 if(panel.scrollTop>panel.querySelector('.bioHead').offsetHeight)panel.scrollTop=panel.querySelector('.bioHead').offsetHeight;
 $$('.bioTabs button',panel).forEach(b=>b.classList.toggle('sel',b.dataset.do.endsWith(':'+k)));
 if(k===0)body.innerHTML=p.bio.map(t=>`<p>${linked(t)}</p>`).join('');
 if(k===1)body.innerHTML=p.events.map(ev=>`<div class="event"><b>${esc(ev.date)}</b><p>${linked(ev.text)}</p></div>`).join('');
 if(k===2)body.innerHTML=`<div class="relations">${p.relations.map(r=>`<div>${who(r.name)?mug(who(r.name)):esc(r.name)}<p>${esc(r.text)}</p></div>`).join('')}</div>`;
 if(k===3||k===4)body.innerHTML=(k===3?p.files:p.records).map(r=>`<details><summary>${esc(r.title)}</summary><div class="recordText">${fmt(r.text)}</div></details>`).join('');
 if(k===5)body.innerHTML=(p.scenes||[]).map(s=>{
  const l=stages[s].lines.findIndex(r=>who(r[0])===p);
  return readButton(s,Math.max(0,l),label(s)+icon('right'),'lineBtn')
 }).join('')||'<p>本篇无单独出场记录，可在关系页查看相关人物。</p>';
};
function picThumb(k){return btn('picture:'+k,`<img src="cg/${k}.webp" alt="${gallery[k]}" loading="lazy">`,'thumb')}
const pictures=Object.keys(gallery);
cmd.picture=(key)=>{
 const i=pictures.indexOf(key),s=stages.findIndex(e=>key in e.pictures);
 openPane('剧情插图　/　'+gallery[key],`<img class="largePicture" src="cg/${key}.webp" alt=""><div class="picFooter">
 ${ib('picture:'+pictures[(i+pictures.length-1)%pictures.length],'left','上一张')}<span>${pad(i+1)} / ${pictures.length}</span>${ib('picture:'+pictures[(i+1)%pictures.length],'right','下一张')}
 ${readButton(s,stages[s].pictures[key],stages[s].code+'　回到剧情 '+icon('right'),'more')}</div>`,'galleryDialog')
};
function mediaPage(){
 const tracks=[...Object.keys(songsIndex),...songs.filter(k=>!songsIndex[k])];
 main.innerHTML=`<div class="wrap subpage">${pageTitle('音乐与画廊','SOUND & ART')}
 <div class="mediaGrid"><div><h2>剧情插图 <small>${pictures.length}</small></h2><div class="gallery">${pictures.map(k=>`<div>${picThumb(k)}<h3>${gallery[k]}</h3></div>`).join('')}</div></div>
 <div class="player"><h2>本地配乐 <small>${tracks.length}</small></h2><label>音量<input type="range" min="0" max="1" step=".05" id="vol" value="${prefs.volume}"></label>
 <div class="playlist">${tracks.map((k,i)=>btn('song:'+k,`<small>${pad(i+1)}</small> ${esc(trackName(k))}<span class="playIcon"></span>`,'lineBtn')).join('')}</div></div>
 </div></div>`;
 $('vol').oninput=e=>{track.volume=prefs.volume=+e.target.value;save()};syncSound()
}
function shelf(){
 const last=prefs.last;
 main.innerHTML=`<div class="wrap subpage">${pageTitle('我的记录','READING LOG')}<p class="muted">${stored?'记录保存在当前设备，已读 '+prefs.read.length+' / 23 节。':'当前浏览器无法保存长期记录。'}</p>
 <h2>上次阅读</h2>${last?result(last.s,last.l):'<div class="empty">开始阅读后，这里会记住你读到的那句话。</div>'}
 <h2>我的书签 <small>${prefs.marks.length}</small></h2>${prefs.marks.map(k=>`<div class="shelfRow">${result(...k.split('-').map(Number))}${ib('del:'+k,'star','移除书签','marked')}</div>`).join('')||'<div class="empty">在阅读页点书签，即可收藏当前句。</div>'}
 <h2>分节进度</h2>${Object.entries(prefs.positions).map(([s,l])=>readButton(s,l,label(s)+'　·　'+(l+1)+' / '+stages[s].lines.length,'lineBtn')).join('')}</div>`
}
cmd.del=k=>{prefs.marks=prefs.marks.filter(m=>m!==k);save();shelf()};
function result(s,l){
 const [name,text]=stages[s].lines[l];
 return readButton(s,l,`<small>${label(s)}　/　${l+1}</small><span>${name?esc(name)+'　':''}${fmt(text)}</span>`,'result')
}
cmd.search=()=>{
 openPane('档案检索',`<label class="field">${icon('search')}<input id="query" type="search" placeholder="输入台词、章节、人物或地点" autocomplete="off"></label><div id="hits"></div>`);
 const q=$('query');q.focus();
 q.oninput=()=>{
  const key=q.value.trim().toLowerCase(),hits=$('hits');
  if(!key){hits.innerHTML='<p class="muted">搜索《巴别塔》全部 23 节原文、剧情概述和人物资料。</p>';return}
  const match=s=>s.toLowerCase().includes(key);
  const peopleHits=people.filter(p=>match([p.name,...p.aliases,p.group,p.role,p.origin].join(' ')));
  let out=peopleHits.map(p=>btn('person:'+p.i,esc(p.name),'secondary')).join(' ');
  out+=recap.map((r,i)=>match([r.title,r.place,r.date,...r.paragraphs].join(' '))?btn('summary:'+i,'概述　/　'+r.title,'lineBtn'):'').join('');
  const lines=[];
  stages.forEach((s,i)=>{
   if(match(label(i)))out+=readButton(i,0,label(i),'lineBtn');
   s.lines.forEach(([n,t],j)=>{if(match(n+' '+t))lines.push([i,j])})
  });
  hits.innerHTML=out+`<p class="muted">匹配原文 ${lines.length} 条</p>`+lines.map(row=>result(...row)).join('')
 };
 q.oninput()
};
cmd.summary=i=>{storyTab='recap';go('home');cmd.scroll(i)};
cmd.info=()=>openPane('关于泰拉档案馆',`<div class="about"><h2>巴别塔 · 离线阅读版</h2>
 <p>本篇包含完整剧透。23 节原文可在小说阅读与逐句演出之间切换，阅读位置、设置和书签保存在本机。配乐默认关闭，点击音量图标开启。演出随剧情切换音乐，原文没有配乐的部分会留白。</p>
 <p>逐句模式按脚本展示场景、立绘、表情与博士回应，简化镜头、特效、过场和音效。人物资料限本篇相关角色。相同名称的干员、不同身份或同名配角请结合故事时间辨认。</p>
 <p>泰拉编年史保留原版 116 篇索引，其他篇章仍为概要。只有本篇配置双模式阅读。</p><h3>资料与版权</h3>
 <p>剧情与美术归鹰角网络及相应权利人所有。非官方个人阅读整理，剧情概述与人物生平为重新撰写。外部资料链接需联网。</p>
 <p><a href="https://prts.wiki/w/巴别塔">PRTS · 巴别塔与音乐鉴赏 ↗</a><br><a href="https://prts.wiki/w/剧情一览">PRTS · 剧情一览与插图 ↗</a><br><a href="https://prts.wiki/w/泰拉年表">PRTS · 泰拉年表 ↗</a><br><a href="https://github.com/Kengxxiao/ArknightsGameData">ArknightsGameData · 国服剧情及干员档案 ↗</a></p>
 <details><summary>各节对应出处</summary>${stages.map((s,i)=>`<p><a href="${s.url}">${label(i)} ↗</a></p>`).join('')}</details></div>`);
go('home');

