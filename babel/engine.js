'use strict';
const $=id=>document.getElementById(id), $$=(s,el=document)=>Array.from(el.querySelectorAll(s));
const main=$('main'), mast=$('mast'), panel=$('panel'), track=$('track');
const {stages,sprites,spriteNames,gallery,songs}=STORY;
const people=window.PEOPLE||[], recap=window.RECAP||[];
const paths={
 home:'M3 9 12 2l9 7v12h-7v-8h-4v8H3Z',
 book:'M12 5Q8 2 2 4v15q6-2 10 1 4-3 10-1V4q-6-2-10 1v15',
 play:'M6 3 21 12 6 21Z',pause:'M8 4v16M16 4v16',
 sound:'M3 9h4l5-5v16l-5-5H3Zm13-1q4 4 0 8m3-11q7 7 0 14',
 mute:'M3 9h4l5-5v16l-5-5H3Zm13 0 6 6m0-6-6 6',
 music:'M9 17V5l12-2v12M9 17a3.5 3 0 1 0-7 0 3.5 3 0 0 0 7 0M21 15a3.5 3 0 1 0-7 0 3.5 3 0 0 0 7 0',
 menu:'M8 5h14M8 12h14M8 19h14M2 5h1m-1 7h1m-1 7h1',
 file:'M5 3h14v18H5zM9 8h6m-6 4h6m-6 4h4',archive:'M3 4h18v5H3zM5 9v12h14V9m-9 4h4',
 user:'M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0M4 21v-2a8 6 0 0 1 16 0v2',
 users:'M13 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0M2 21v-2a7 6 0 0 1 14 0v2M17 4q6 3 0 7m1 3q5 1 4 7',
 time:'M3 11a9 9 0 1 1 2 7M3 5v6h6m3-4v6l4 2',
 rail:'M4 5h5m4 0h7M4 19h7m4 0h5M4 12h2m4 0h10M11 3l2 2-2 2-2-2zM8 10l2 2-2 2-2-2zM13 17l2 2-2 2-2-2z',
 img:'M3 4h18v16H3zM3 17l5-5 5 5 4-4 4 4M16 9a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0',
 sun:'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1m0-14-1 1M6 18l-1 1M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0',
 pin:'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
 search:'M17 17l5 5M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0',
 star:'M6 3h12v18l-6-4-6 4z', left:'M15 5l-7 7 7 7', right:'M9 5l7 7-7 7',
 back:'M21 12H3l8 8m-8-8 8-8', arrow:'M3 12h18l-8 8m8-8-8-8',
 info:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M12 11v6m0-10v.5',
 close:'M5 5l14 14M19 5 5 19', check:'M4 12l5 5L20 6',
 full:'M9 3H3v6m12-6h6v6M3 15v6h6m6 0h6v-6', hide:'M2 3l20 18M4 9l-2 3q6 9 13 6m5-3 2-3Q15 3 9 6',
 sort:'M6 3v18l-4-4m4 4 4-4M13 5h8m-8 5h6m-6 5h4',tune:'M3 7h4m4 0h10M3 17h10m4 0h4M7 5h4v4H7zm6 10h4v4h-4z'
};
const icon=(name,w=19)=>`<svg width="${w}" height="${w}" viewBox="0 0 24 24" stroke="currentColor" stroke-width="${name==='pause'?4:1.7}" fill="${name==='play'?'currentColor':'none'}" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${paths[name]}"/></svg>`;
const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const pad=n=>String(n).padStart(2,'0'),clamp=(x,a,b)=>Math.min(Math.max(x,a),b);
const btn=(action,html,cls='',title='')=>`<button type="button" data-do="${esc(action)}" class="${cls}" ${title?'aria-label="'+esc(title)+'" title="'+esc(title)+'"':''}>${html}</button>`;
const ib=(action,ic,t,cls='')=>btn(action,icon(ic,20),'ib '+cls,t);
const cmd={};
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-do]');if(!b)return;
 const [key,...args]=b.dataset.do.split(':');
 if(cmd[key])cmd[key](...args);
});
const storageKey='babel.library.v1';
const prefs={marks:[],positions:{},last:null,mode:'novel',size:18,light:false,volume:.5,speed:1,nick:'博士',music:false,read:[],favorites:[]};
let stored=true;
try{Object.assign(prefs,JSON.parse(localStorage.getItem(storageKey)||'{}'))}catch{stored=false}
function save(){try{localStorage.setItem(storageKey,JSON.stringify(prefs))}catch{stored=false}}
let screenName='home', overlays=[], origin=null;
function openPane(title,content,cls=''){
 if(!panel.open){panel.showModal();document.body.classList.add('modal');stopAuto()}
 panel.className=cls;
 panel.innerHTML=`<div class="paneHead">${overlays.length?ib('paneBack','back','返回'):''}<b>${esc(title)}</b>${ib('dismiss','close','关闭')}</div><div class="paneBody">${content}</div>`;
 panel.scrollTop=0;
}
function stackPane(){
 if(!panel.open)return;
 const box=document.createElement('div');
 const top=panel.scrollTop,cls=panel.className;
 while(panel.firstChild)box.append(panel.firstChild);
 overlays.push({box,top,cls});
}
cmd.paneBack=()=>{
 if(!overlays.length){cmd.dismiss();return}
 const last=overlays.pop();panel.replaceChildren(...last.box.childNodes);panel.className=last.cls;panel.scrollTop=last.top;
};
cmd.dismiss=()=>{overlays=[];panel.close();document.body.classList.remove('modal')};
panel.addEventListener('cancel',e=>{e.preventDefault();cmd.paneBack()});
panel.addEventListener('click',e=>{if(e.target===panel){const r=panel.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY>r.bottom||e.clientY<r.top)cmd.dismiss()}});
let toastTimer;
function toast(text){
 $('toast')?.remove();
 const el=document.createElement('div');el.id='toast';el.textContent=text;(panel.open?panel:document.body).append(el);
 clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.remove(),1900);
}
const peopleMap=new Map();
people.forEach((p,i)=>{p.i=i;[p.name,...(p.aliases||[])].forEach(n=>peopleMap.set(n,p))});
const who=name=>peopleMap.get(name)||peopleMap.get(name.replace(/[“”]/g,''));
function nameBtn(n){
 if(n==='伊内丝&W')return nameBtn('伊内丝')+'&amp;'+nameBtn('W');
 const p=who(n);
 if(p)return btn('person:'+p.i,esc(n),'link');
 const extra=sideRoles.get(n);
 return extra?btn('minor:'+extra.i,esc(n),'link'):esc(n)
}
const avatar=(p)=>`<img class="avatar" src="${esc(p.avatar)}" alt="">`;
const mug=p=>btn('person:'+p.i,avatar(p)+`<span>${esc(p.name)}</span>`,'mug');
function actor(id){
 const [base,face,x,y,w,h,W,H]=sprites[id];
 return `<span class="actor"><img src="actors/${base}.webp" alt="">${face!=null?`<img style="left:${100*x/W}%;top:${100*y/H}%;width:${100*w/W}%;height:${100*h/H}%" src="actors/${face}.webp" alt="">`:''}</span>`;
}
function fmt(text){
 const nick=prefs.nick||'博士';
 return esc(text.replaceAll('Dr.{@nickname}',nick==='博士'?'博士':'Dr.'+nick).replaceAll('{@nickname}',nick))
 .replaceAll('&lt;i&gt;','<i>').replaceAll('&lt;/i&gt;','</i>').replace(/&lt;color=#[a-f0-9]+&gt;/gi,'<em>').replaceAll('&lt;/color&gt;','</em>');
}
const personTokens=[...peopleMap.keys()].filter(x=>(x.length>1||x==='W')&&!['老师','魔王','刺杀者','预言家','赦罪师'].includes(x)).sort((a,b)=>b.length-a.length);
const mentions=personTokens.length?new RegExp('('+personTokens.map(n=>n.replace(/[.*+?^$\u007b}()|[\]\\]/g,'\\$&')).join('|')+')','g'):null;
function linked(s){return mentions?s.split(mentions).map((p,i)=>i%2?nameBtn(p):esc(p)).join(''):esc(s)}
function storyText(s,stage,line){
 if(!mentions)return fmt(s);
 let occurrence=0;
 return s.split(mentions).map((p,i)=>{
  if(i%2===0)return fmt(p);
  if(p==='奥达'&&stage===4&&(line===253||line===263&&occurrence++===0))
   return btn('person:'+who('奥达医生').i,p,'link');
  if(p==='好运'&&((stage===3&&[76,78,150].includes(line))||(stage===5&&[21,93].includes(line))||stage>5))return p;
  return nameBtn(p)
 }).join('')
}
const coverIds=['49_i01','49_i02','32_i07','49_g9_cyclopsroom','49_i03_1','49_i04','49_i05','49_i06_2','49_i07','49_i22','49_i08','bg_battlefield','bg_iceforest_1','49_i09','49_i10_1','49_g7_councilchamber','49_i11','49_g15_rhodesdeck_n','49_g14_rhodesdeck_d','49_i17','49_g10_theresaoffice','49_i13','49_i20_2'];
const cover=i=>(coverIds[i] in gallery?'cg/':'bg/')+coverIds[i]+'.webp';
const label=i=>`${stages[i].code}　${stages[i].title} · ${stages[i].part}`;
const frames=stages.map(s=>{let state;return s.lines.map((_,j)=>state=s.changes[j]||state)});
const songsIndex={theme0:'Storyteller',theme1:"Fire’s Embrace",theme2:'The Opening',memory_loop:'Founding Stone',desolate_loop:'Silent Tales'};
const trackName=k=>songsIndex[k]||k?.replace(/_loop$/,'').replaceAll('_',' ')||'无配乐';
let audioKey='',introOf='',forcedTrack='',playingWanted=false;
function syncSound(){
 $$('[data-do="sound"]').forEach(el=>{el.innerHTML=icon(prefs.music?'sound':'mute',20);el.title=prefs.music?'关闭配乐':'开启配乐';el.setAttribute('aria-label',el.title);el.classList.toggle('lit',prefs.music)});
 $$('[data-now]').forEach(el=>el.textContent=trackName(audioKey||'theme0'));
 $$('[data-do^="song:"]').forEach(el=>{let active=prefs.music&&el.dataset.do==='song:'+audioKey;el.classList.toggle('lit',!!active);const k=el.querySelector('.playIcon');if(k)k.innerHTML=icon(active?'pause':'play',16)});
}
function play(key,intro=''){
 if(!prefs.music||!key){track.pause();audioKey=key||'';playingWanted=false;syncSound();return}
 if(key===audioKey&&playingWanted){syncSound();return}
 playingWanted=true;audioKey=key;introOf=intro?key:'';
 track.src='audio/'+(intro||key)+'.mp3';track.loop=!intro;track.volume=prefs.volume;
 track.play().catch(e=>{if(e.name!=='AbortError'){playingWanted=false;prefs.music=false;syncSound();toast('点击音量按钮开启配乐')}});syncSound();
}
track.onended=()=>{if(introOf&&prefs.music){playingWanted=false;play(introOf)}};
function adjustMusic(){
 if(isReader()){
  const cue=frames[pos.s][pos.l][4];
  play(cue?.[0],cue?.[1]);
 }else play(forcedTrack||'theme0');
}
cmd.sound=()=>{prefs.music=!prefs.music;save();adjustMusic();if(!audioKey&&prefs.music)toast('配乐已开启，当前段落为静音')};
cmd.song=k=>{if(prefs.music&&audioKey===k){cmd.sound();return}forcedTrack=k;prefs.music=true;save();play(k)};
document.addEventListener('visibilitychange',()=>{
 if(document.hidden){track.pause();stopAuto();save()}
 else if(playingWanted&&prefs.music)track.play().catch(()=>{playingWanted=false;prefs.music=false;syncSound()})
});
window.addEventListener('pagehide',save);
function showProgress(){
 const s=prefs.last?.s||0,l=prefs.last?.l||0;
 return {s,l,done:prefs.read.length};
}
function setScreen(name){
 stopAuto();cmd.dismiss();screenName=name;
 document.body.className=name+(name==='novel'&&prefs.light?' light':'');
 window.scrollTo(0,0);
}
window.terraBack=()=>{
 if(panel.open)cmd.paneBack();
 else if(isReader())cmd.exitRead();
 else if(screenName!=='home')cmd.go('home');
 else return false;
 return true
};
document.addEventListener('keydown',e=>{
 if(panel.open)return;
 if(e.key==='Escape'){window.terraBack();return}
 if(e.target.matches('input,select,textarea'))return;
 if(e.key==='/'){e.preventDefault();cmd.search()}
 if(screenName==='vn'&&!e.target.matches('button')&&['ArrowLeft','ArrowRight',' '].includes(e.key)){
  e.preventDefault();cmd.step(e.key==='ArrowLeft'?-1:1)
 }
});

