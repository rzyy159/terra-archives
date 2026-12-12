let bannerIndex=0,selectedGroup=0,storyTab='directory';
const branch=volumeId>=32&&volumeId<=38;
const bookCode=volumeId<20?'EPISODE　/　'+pad(volumeId-2):branch?'INTEGRATED STRATEGIES　/　'+pad(volumeId-31):volumeId===75?'INTERMEZZI　 /　 BB':book.label+'　 /　'+book.series;
const libraryLink=id=>'read.html?id='+id;
cmd.timeline=()=>{if(document.referrer.endsWith('index.html')&&history.length>1)history.back();else location.replace('index.html')};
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
function openingLink(){
 return OPENINGS[volumeId]?btn('opening',icon('play',16)+' 活动开场影像','secondary opening'):''
}
cmd.opening=()=>{
 if(!OPENINGS[volumeId])return;
 track.pause();playingWanted=false;
 openPane('活动开场　/　'+book.name,'<video controls playsinline autoplay src="'+OPENINGS[volumeId]+'"></video>','galleryDialog')
};
function home(){
 const {s,l,done}=showProgress(),resume=!!prefs.last;
 main.innerHTML=`<div class="hero ${volumeId===75?'':'chapter'}" id="hero">
 <div class="sky" id="sky"></div><div class="measure"></div>
 <div class="wrap heroBody">
 <div class="breadcrumb"><a href="index.html">${icon('rail',17)}泰拉编年史</a>${icon('right',13)}${esc(book.year)}${icon('right',13)}${esc(isIF?'第 '+(volumeId-31)+' 期':book.label||book.cat)}</div>
 <div class="edition"><span></span> ${esc(bookCode)}</div>
 <h1 class="${book.name.length>11?'longTitle':book.name.length>6?'mediumTitle':''}">${esc(book.name)}<small>${volumeId===75?'BABEL':''}</small></h1>
 <div class="when">${icon('time',17)}${esc(book.date)}　 <i></i>　${icon('pin',17)}${esc(book.place)}</div>
 <p>${volumeId===75?'在成为罗德岛之前，他们曾以巴别塔为名。<br>一对兄妹，一位从石棺中醒来的博士，和一个想让故事有好结局的孩子。':esc(book.lead)}</p>
 <div class="launch">${btn('read:novel:'+s+':'+l,icon('book',21)+(resume?'继续阅读':'小说阅读'),'start')+btn('read:vn:'+s+':'+l,icon('play',17)+(resume?'继续演出':'剧情演出'),'perform')}</div>
 ${resume?`<div class="resume">${label(s)} · 第 ${l+1} 句</div>`:''}
 <div class="slider">${ib('banner:-1','left','上一张插图')}<span><b id="slide">01</b>　/　${pad(banners.length)}</span>${ib('banner:1','right','下一张插图')}</div>
 </div></div>
 <div class="wrap layout">
 <div class="feed"><div class="tabs" id="tabs"></div><div id="bodyText"></div></div>
 <aside><div class="boxHead"><h2>登场人物</h2>${btn('go:cast','本篇 '+featured.length+icon('right',15),'more')}</div>
 <div class="mugs">${featured.slice(0,8).map(mug).join('')}</div>
 <div class="songTile"><div class="coverDisk">${icon('music',24)}</div><div><small>MUSIC　/　章节配乐</small><strong data-now></strong></div>${btn('sound','','ib','开启配乐')}</div>
 <div class="boxHead"><h2>剧情插图</h2>${btn('go:media','画廊 '+icon('right',15),'more')}</div>
 <div class="thumbs">${pictures.slice(0,4).map(picThumb).join('')||'<span class="muted">本篇以场景为主</span>'}</div>${relatedBooks()}
 </aside>
 </div>`;
 cmd.banner(0);cmd.tab(storyTab)
}
cmd.banner=d=>{
 bannerIndex=(bannerIndex+Number(d)+banners.length)%banners.length;
 $('sky').style.backgroundImage='url('+banners[bannerIndex]+')';
 $('hero').classList.toggle('alt',bannerIndex!==0||volumeId!==75);
 $('slide').textContent=pad(bannerIndex+1);
};
cmd.tab=type=>{
 storyTab=type;
 $('tabs').innerHTML=btn('tab:directory',icon('menu')+(isIF?'分支结局':'章节目录')+' <small>'+stages.length+'</small>',type==='directory'?'sel':'')+btn('tab:recap',icon('file')+'剧情概述',type==='recap'?'sel':'')+(supplements.length?btn('tab:supp','补充档案',type==='supp'?'sel':''):'')+`<span class="tabHint">${type==='supp'?supplements.length+' 条补充档案':type==='recap'?(recap.length?recap.length+' 段长篇回顾':'逐节回顾'):'已读 '+prefs.read.length+' / '+stages.length}</span>`;
 if(type==='supp'){extras();return}
 if(type==='recap'){
  if(!recap.length){shortRecap();return}
  const warning=isIF?'以下路线包含互斥结局与假想未来，请分别阅读。':volumeId===39?'从同一片绿洲出发，下面三种结局互相独立。':volumeId===28?'中间六段分别讲述不同选择的后果。':'';
  $('bodyText').innerHTML=overviewTools(false)+(warning?'<div class="branchNote">'+warning+'</div>':'')+`<div class="recapNav">${recap.map((r,i)=>btn('scroll:'+i,pad(i+1)+'　'+esc(r.title))).join('')}</div>`+
  recap.map((r,i)=>`<section class="recap" id="sum${i}"><div class="meta">${r.date}　 /　${r.place}</div><h2>${r.title}</h2>
  <div class="recapCast">${r.cast.map(recapPerson).join('')}</div>${r.paragraphs.map((t,j)=>(j===1?`<img loading="lazy" class="storyArt" src="${cover(r.stage)}" alt="${esc(r.title)}">`:'')+`<p>${linked(t)}</p>`).join('')}
  <div class="sourceStage">${esc(recapSource(i))}</div>
  <div class="btnRow">${btn('read:novel:'+r.stage+':0','阅读原文 '+icon('book'),'secondary')+btn('read:vn:'+r.stage+':0','观看演出 '+icon('play',14),'secondary')+btn('scroll:top','返回目录','more')}</div></section>`).join('')+endingNote();
  return
 }
 $('bodyText').innerHTML=openingLink()+(isIF?'<p class="branchNote">各个结局独立阅读，包含可能的未来、梦境和戏中故事。可从「补充档案」查看后记及探索事件。</p>':'')+stages.map((s,i)=>`<div class="stageRow">
 ${btn(`read:${prefs.mode}:${i}`,`<div class="still"><img loading="lazy" src="${cover(i)}" alt=""><b>${pad(i+1)}</b></div>
 <div class="stageName"><small>${s.code}</small><h3>${esc(s.title)}</h3>${s.video?'<small>含过场</small>':''}</div>
 <span class="part ${s.part==='幕间'?'inter':''}">${s.part}</span><span class="stamp">${prefs.read.includes(i)?'✓ 已读':prefs.positions[i]!=null?'读至 '+(prefs.positions[i]+1)+' 句':s.lines[0][2]==='video'?'过场视频':s.lines.length+' 句'}</span>`,'openStage')}
 <div class="modeButtons">${ib('read:novel:'+i,'book','小说阅读 · '+label(i))+ib('read:vn:'+i,'play','剧情演出 · '+label(i))}</div></div>`).join('')+endingNote()
};
cmd.scroll=i=>$(i==='top'?'tabs':'sum'+i).scrollIntoView({behavior:'smooth'});
function pageTitle(title,sub){
 return `<div class="sectionTitle"><small>TERRA　//　${sub}</small><h1>${title}</h1>${btn(initial===screenName?'timeline':'go:home',(initial===screenName?'返回时间轴 ':'返回本篇 ')+icon('arrow'),'more')}</div>`
}
const groupNames=['本篇人物','干员','其他人物','剧情配角','全库'];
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
 const list=(!selectedGroup?featured:people).filter(p=>filter(p)&&(!selectedGroup||selectedGroup===4||(selectedGroup===1&&p.isOperator)||(selectedGroup===2&&!p.isOperator)));
 let html=list.map(p=>btn('person:'+p.i,avatar(p)+`<div><h3>${p.name}</h3><small>${esc(p.roles[volumeId]||p.role)}</small></div>`,'personCard')).join('');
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
 openPane('人物档案　/　'+p.name,`<div class="bioHead">${portrait(p)}<div>
 <small>${p.isOperator?'OPERATOR':'CHARACTER'}　//　${esc(p.group)}</small><h2>${esc(p.name)}</h2><p>${esc(p.roles[volumeId]||p.role)}</p>
 <div>${esc([p.race,p.origin].filter(Boolean).join('　/　'))}</div>
 ${p.aliases.length?`<span>${p.aliases.map(esc).join('　·　')}</span>`:''}</div></div>
 <div class="bioTabs">${['人物生平',(p.events.length||p.appear.length)?'重大事件':'',p.relations.length?'人物关系':'',(p.fc||p.files.length)?'档案 '+(p.fc||p.files.length):'',(p.rc||p.records.length)?'密录 '+(p.rc||p.records.length):'','关联剧情',p.mc?'模组 '+p.mc:''].map((text,n)=>text?btn('bio:'+index+':'+n,text):'').join('')}</div><div id="bioContent"></div>
 <div class="refs"><a href="${esc(p.source)}" target="_blank" rel="noopener">资料来源 ↗</a></div>`,'bio');
 cmd.bio(index,0)
};
function recordLinks(s){
 return s.split('\n').map(line=>{
  const sep=line.indexOf('　'),n=line.slice(0,sep);
  return sep>0&&who(n)?nameBtn(n)+'　'+linked(line.slice(sep+1)):linked(line)
 }).join('\n')
}
cmd.bio=(i,k)=>{
 const p=people[i];k=+k;
 const body=$('bioContent');
 if(panel.scrollTop>panel.querySelector('.bioHead').offsetHeight)panel.scrollTop=panel.querySelector('.bioHead').offsetHeight;
 $$('.bioTabs button',panel).forEach(b=>b.classList.toggle('sel',b.dataset.do.endsWith(':'+k)));
 const activeTab=panel.querySelector('.bioTabs .sel');
 if(activeTab){
  const bar=activeTab.parentElement;
  if(activeTab.offsetLeft<bar.scrollLeft||activeTab.offsetLeft+activeTab.offsetWidth>bar.scrollLeft+bar.clientWidth)
   bar.scrollLeft=activeTab.offsetLeft-16
 }
 if(k===0)body.innerHTML=introduce(p);
 if(k===6){
  if(!window.MODULES){
   body.textContent='正在打开模组资料…';
   loadFile('modules.js').then(()=>{if(body===$('bioContent')&&panel.querySelector('.bioTabs .sel')?.dataset.do==='bio:'+i+':6')cmd.bio(i,6)}).catch(()=>{body.textContent='本地模组资料未找到。'});return
  }
  body.innerHTML=(MODULES[p.name]||[]).map(r=>'<details><summary>'+esc(r.title)+'</summary><div class="recordText">'+linked(r.text)+'</div></details>').join('');return
 }
 if(k===1){body.innerHTML=events(p);return}
 if(k===5){body.innerHTML=appearances(p);return}
 if((k===3||k===4)&&p.k){
  if(!RECORDS[p.k]){fetchProfile(p,k,body);return}
  [p.files,p.records]=RECORDS[p.k];
 }
 
 if(k===2)body.innerHTML=`<div class="relations">${p.relations.map(r=>`<div>${who(r.name)?mug(who(r.name)):esc(r.name)}<p>${esc(r.text)}</p></div>`).join('')}</div>`;
 if(k===3||k===4)body.innerHTML=(k===3?p.files:p.records).map(r=>`<details><summary>${esc(r.title)}</summary><div class="recordText">${recordLinks(r.text)}</div></details>`).join('');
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
 ${openingLink()}<div class="mediaGrid"><div><h2>剧情插图 <small>${pictures.length}</small></h2><div class="gallery">${pictures.map(k=>`<div>${picThumb(k)}<h3>${gallery[k]}</h3></div>`).join('')}</div></div>
 <div class="player"><h2>本地配乐 <small>${tracks.length}</small></h2><label>音量<input type="range" min="0" max="1" step=".05" id="vol" value="${prefs.volume}"></label>
 <div class="playlist">${tracks.map((k,i)=>btn('song:'+k,`<small>${pad(i+1)}</small> ${esc(trackName(k))}<span class="playIcon"></span>`,'lineBtn')).join('')}</div></div>
 </div></div>`;
 $('vol').oninput=e=>{track.volume=prefs.volume=+e.target.value;save()};syncSound()
}
function shelf(){
 const last=prefs.last;
 main.innerHTML=`<div class="wrap subpage">${pageTitle('我的记录','READING LOG')}<p class="muted">${stored?'记录保存在当前设备，已读 '+prefs.read.length+' / '+stages.length+' 节。':'当前浏览器无法保存长期记录。'}</p>
 ${recentBooks()}<h2>本篇上次阅读</h2>${last?result(last.s,last.l):'<div class="empty">开始阅读后，这里会记住你读到的那句话。</div>'}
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
  if(!key){hits.innerHTML='<p class="muted">搜索本篇原文、概述和人物资料。</p>'+btn('global','搜索全部篇章','secondary');return}
  const match=s=>s.toLowerCase().includes(key);
  const peopleHits=people.filter(p=>match([p.name,...p.aliases,p.group,p.role,p.origin].join(' ')));
  let out=peopleHits.map(p=>btn('person:'+p.i,esc(p.name),'secondary')).join(' ');
  out+=recap.map((r,i)=>match([r.title,r.place,r.date,...r.paragraphs].join(' '))?btn('summary:'+i,'概述　/　'+r.title,'lineBtn'):'').join('');
  const lines=[];
  stages.forEach((s,i)=>{
   if(match(label(i)+' '+s.intro))out+=readButton(i,0,label(i),'lineBtn');
   s.lines.forEach(([n,t],j)=>{if(match(n+' '+t))lines.push([i,j])})
  });
  hits.innerHTML=btn('global','搜索全部篇章','secondary')+out+`<p class="muted">匹配原文 ${lines.length} 条</p>`+lines.map(row=>result(...row)).join('')
 };
 q.oninput()
};
cmd.summary=i=>{storyTab='recap';go('home');cmd.scroll(i)};
cmd.info=()=>openPane('关于泰拉档案馆',`<div class="about"><h2>${esc(book.name)} · 离线阅读版</h2>
 <p>本篇包含完整剧透。${stages.length} 节原文可在小说阅读与逐句演出之间切换，阅读位置、设置和书签保存在本机。配乐默认关闭，点击音量图标开启。演出随剧情切换音乐，原文没有配乐的部分会留白。</p>
 <p>逐句模式按脚本展示场景、立绘、表情与博士回应，简化镜头、特效、过场和音效。人物库含干员档案、主要人物生平与配角出场记录。相同名称的干员、不同身份或同名配角请结合故事时间辨认。</p>
 <p>116 篇可离线浏览。剧情概述包括整理撰写的篇章回顾和国服分节梗概。配角按台词署名整理，个别没有专属立绘的角色使用场景图。</p><h3>资料与版权</h3>
 <p>剧情与美术归鹰角网络及相应权利人所有。篇章概述与人物生平结合原作资料整理，分节梗概、干员档案和密录取自国服游戏数据。整理日期为 2026 年 12 月 12 日。外部资料链接需联网。</p>
 <p><a href="https://prts.wiki/w/情报处理室">PRTS · 情报处理室 ↗</a><br><a href="https://prts.wiki/w/剧情一览">PRTS · 剧情一览与插图 ↗</a><br><a href="https://prts.wiki/w/泰拉年表">PRTS · 泰拉年表 ↗</a><br><a href="https://github.com/Kengxxiao/ArknightsGameData">ArknightsGameData · 国服剧情及干员档案 ↗</a></p>
 <details><summary>各节对应出处</summary>${stages.map((s,i)=>`<p><a href="${s.url}">${label(i)} ↗</a></p>`).join('')}</details></div>`);

