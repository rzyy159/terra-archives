const pos={s:0,l:0};
const isReader=()=>screenName==='novel'||screenName==='vn';
let autoTimer=0,auto=false,readerEpoch=0,skipScroll=false;
function stopAuto(){
 auto=false;clearTimeout(autoTimer);
 if($('auto'))$('auto').textContent='自动';
}
function autoStep(){
 clearTimeout(autoTimer);
 if(!auto||screenName!=='vn')return;
 let row=stages[pos.s].lines[pos.l];
 if(row[2]==='response'||pos.l===stages[pos.s].lines.length-1){stopAuto();return}
 autoTimer=setTimeout(()=>cmd.step(1,'auto'),(1700+row[1].length*118)/prefs.speed);
}
cmd.auto=()=>{if(auto)stopAuto();else{auto=true;$('auto').textContent='暂停';autoStep()}};
const readButton=(s,l,text,cls='')=>btn(`read:${prefs.mode}:${s}:${l}`,text,cls);
function bookmarkKey(){return pos.s+'-'+pos.l}
function updateMark(){
 const b=$('mark');if(!b)return;
 b.classList.toggle('marked',prefs.marks.includes(bookmarkKey()));
 b.title=b.classList.contains('marked')?'取消书签':'添加书签';
 b.setAttribute('aria-label',b.title)
}
function progress(){
 prefs.positions[pos.s]=pos.l;prefs.last={...pos};prefs.mode=screenName;
 if(pos.l===stages[pos.s].lines.length-1&&!prefs.read.includes(pos.s))prefs.read.push(pos.s);
 save();
 try{localStorage.setItem('terra.continue',JSON.stringify({id:volumeId,code:stages[pos.s].code,s:pos.s,l:pos.l,time:Date.now()}))}catch{}
 const count=stages[pos.s].lines.length;
 $('currentLine').textContent=pad(pos.l+1)+' / '+count;
 $('seek').value=pos.l;
 $('seek').style.setProperty('--progress',((pos.l+1)/count*100)+'%');
 updateMark();adjustMusic()
}
cmd.mark=()=>{
 const key=bookmarkKey(),i=prefs.marks.indexOf(key);
 if(i<0)prefs.marks.unshift(key);else prefs.marks.splice(i,1);
 updateMark();save();toast(i<0?'已添加书签':'书签已移除')
};
function toolbar(){
 const s=stages[pos.s];
 mast.innerHTML=`<div class="toolbar">
 ${ib('exitRead','back','退出阅读')}
 ${btn('chapter',icon('menu')+`<span>${s.code}　${s.title} <small>${s.part}</small></span>`,'current')}
 <div class="readerTools">
 ${btn('switch',icon(screenName==='novel'?'play':'book')+`<span>${screenName==='novel'?'剧情演出':'小说阅读'}</span>`,'switcher')}
 <button id="mark" class="ib" data-do="mark">${icon('star')}</button>
 ${ib('sound','mute','开启配乐')+ib('settings','tune','阅读设置')}
 ${screenName==='vn'?ib('hide','hide','隐藏对话框')+ib('full','full','切换全屏','full'):''}
 </div></div>`;
}
function bar(){
 return `<div class="readingBar">
 ${ib('step:-1','left','上一句')}
 <input type="range" min="0" id="seek" aria-label="定位剧情" max="${stages[pos.s].lines.length-1}">
 <span id="currentLine"></span>
 ${ib('step:1','right','下一句')}
 ${screenName==='vn'?btn('log','回看')+btn('auto','<span id="auto">自动</span>'):btn('next',isIF&&pos.s?'结局':'下一节','nextSec')}
 </div>`
}
cmd.switch=()=>cmd.read(screenName==='novel'?'vn':'novel',pos.s,pos.l);
cmd.read=(mode=prefs.mode,s=0,l)=>{
 if(!isReader())origin={name:screenName,top:scrollY};
 readerEpoch++;skipScroll=true;
 setScreen(mode);
 pos.s=+s;pos.l=clamp(+(l??prefs.positions[s]??0),0,stages[s].lines.length-1);
 toolbar();
 if(mode==='novel')novel();else{
  main.innerHTML=`<div class="stage" id="stage" data-do="advance"><div id="backdrop"></div><div id="cast"></div><div id="dial"></div></div>`+bar();
  draw()
 }
 $('seek').oninput=e=>jumpLine(+e.target.value);
 progress()
};
cmd.exitRead=()=>{
 readerEpoch++;stopAuto();if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});
 go(origin?.name||'home');window.scrollTo(0,origin?.top||0);origin=null
};
function stageList(){
 return stages.map((s,i)=>btn('read:'+screenName+':'+i,`<small>${pad(i+1)}</small><span>${s.code}　${s.title}</span><em>${s.part}</em>${prefs.read.includes(i)?icon('check',16):''}`,'lineBtn '+(pos.s===i?'lit':''))).join('')
}
cmd.chapter=()=>{openPane('章节目录　/　'+stages.length+' 节',stageList(),'compact');panel.querySelector('.lit')?.scrollIntoView({block:'center'})};
cmd.hide=()=>{stopAuto();document.body.classList.toggle('hiddenUI')};
cmd.full=()=>{if(document.fullscreenElement)document.exitFullscreen();else if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen().catch(()=>toast('请旋转设备或使用系统全屏'));else toast('请旋转设备以横屏阅读')};
cmd.advance=()=>{if(document.body.classList.contains('hiddenUI'))cmd.hide();else if(stages[pos.s].lines[pos.l][2]!=='response')cmd.step(1)};
cmd.step=(d,manual='yes')=>{
 if(manual==='yes')stopAuto();
 if(document.body.classList.contains('hiddenUI')){cmd.hide();return}
 let n=pos.l+(+d);
 const s=stages[pos.s];
 if(screenName==='vn'){
  while(n>=0&&n<s.lines.length&&s.branch[n]&&!branchVisible(s,n))n+=Number(d);
 }
 if(n<0){if(pos.s)cmd.read(screenName,pos.s-1,stages[pos.s-1].lines.length-1);else toast('已是开篇');return}
 if(n>=stages[pos.s].lines.length){cmd.next();return}
 jumpLine(n,manual);
};
cmd.next=()=>{
 stopAuto();
 if(volumeId===17&&pos.s===18){
  openPane('15-17　/　选择一条情节', [21,19,20].map(j=>btn('read:'+screenName+':'+j+':0',label(j)+icon('right'),'lineBtn')).join(''),'compact');return
 }
 if(volumeId===17&&[19,20,21].includes(pos.s)){cmd.read(screenName,22,0);return}
 if(isIF&&pos.s>0){cmd.chapter();return}
 if(pos.s<stages.length-1)cmd.read(screenName,pos.s+1,0);
 else openPane(book.name+'　/　阅读完成',`<div class="finish"><h2>${esc(book.name)} · 终</h2><p>已读完最后一节。</p>${btn('exitRead','返回档案','primary')}</div>`,'compact')
};
function jumpLine(n,manual='yes'){
 if(manual==='yes')stopAuto();
 pos.l=+n;
 if(screenName==='novel')scrollToLine();else draw();
 progress();autoStep()
}
const selections=prefs.selections||(prefs.selections={});
function branchVisible(s,l){
 const [q,nums]=s.branch[l]||[];
 return q==null||nums.includes(selections[pos.s+'-'+q]??0)
}
cmd.choose=x=>{selections[pos.s+'-'+pos.l]=+x;cmd.step(1)};
function draw(){
 const [bg,cg,slots,focus]=frames[pos.s][pos.l];
 const visual=(cg?'cg/'+cg:'bg/'+bg)+'.webp';
 if($('backdrop').dataset.bg!==visual){
  $('backdrop').dataset.bg=visual;
  $('backdrop').classList.toggle('cg',!!cg);
  $('backdrop').style.backgroundImage='url('+visual+')'
 }
 const stageCast=$('cast');
 const castKey=JSON.stringify(slots);
 if(stageCast.dataset.slots!==castKey){
  stageCast.dataset.slots=castKey;
  stageCast.innerHTML=Object.entries(slots).map(([side,id])=>`<div class="slot side-${side}" data-side="${side}">${actor(id)}</div>`).join('');
 }
 for(const slot of stageCast.children)slot.classList.toggle('dim',['l','r','m'].includes(focus)&&focus!==slot.dataset.side);
 const [name,text,type]=stages[pos.s].lines[pos.l];
 const last=pos.l===stages[pos.s].lines.length-1;
 const s=stages[pos.s],video=s.video&&Math.min(s.lines.length-1,s.videoAt)===pos.l?btn('video:'+pos.s,icon('play')+'观看过场','film'):'';
 $('dial').className=type;
 $('dial').innerHTML=type==='response'?'<div class="choices">'+(s.choices[pos.l]||[text]).map((x,i)=>btn('choose:'+i,fmt(x)+icon('right'),'choice')).join('')+'</div>':
 `<div class="speech">${video}${name?`<div class="speaker">${nameBtn(name)}</div>`:''}<p>${storyText(text,pos.s,pos.l)}</p>${last?btn('next',pos.s===stages.length-1?'结束阅读':isIF&&pos.s?'其他结局':'下一节','end'):`<b class="cue"></b>`}</div>`
}
cmd.log=()=>{
 openPane('本节回看　/　点击句子定位',stages[pos.s].lines.slice(0,pos.l+1).map(([name,text],i)=>btn('jump:'+i,`<small>${name||'旁白'}</small><span>${fmt(text)}</span>`,'historyLine')).join(''));
 panel.scrollTop=panel.scrollHeight;
};
cmd.jump=n=>{cmd.dismiss();jumpLine(+n)};
function novel(){
 let s=stages[pos.s];
 main.innerHTML=`<div id="scrollText"><article class="novelText" style="--fs:${prefs.size}px">
 <div class="novelHead"><b>${s.code}　 /　${s.part}</b><h1>${s.title}</h1></div>
 ${s.lines.map(([name,text,type],i)=>{
  const f=frames[pos.s][i],before=frames[pos.s][i-1];
  const scene=f[1]&&f[1]!==before?.[1]?btn('picture:'+f[1],`<img alt="${gallery[f[1]]}" src="cg/${f[1]}.webp">`,'inlinePic'):'';
  const film=s.video&&Math.min(s.lines.length-1,s.videoAt)===i?btn('video:'+pos.s,icon('play')+'观看过场视频','film'):'';
  const marker=s.branch[i]&&String(s.branch[i-1])!==String(s.branch[i])?'<div class="route">回应选项 '+s.branch[i][1].map(x=>x+1).join(' / ')+'</div>':s.branch[i-1]&&!s.branch[i]?'<div class="route">共同剧情</div>':'';
  return `${film}${marker}${scene}<div id="r${i}" class="passage ${name?'dialogue':''} ${type}"><span class="by">${name?nameBtn(name):''}</span><div>${type==='response'?(s.choices[i]||[text]).map((t,j)=>(j+1)+'　'+fmt(t)).join('<br>'):storyText(text,pos.s,i)}</div>${btn('perform:'+i,icon('play',14),'toVisual','从本句开始演出')}</div>`
 }).join('')}
 <div class="novelEnd">${pos.s?btn('read:novel:'+(pos.s-1)+':0','上一节','secondary'):''}${btn('next',isIF&&pos.s?'其他结局':pos.s<stages.length-1?'下一节 · '+stages[pos.s+1].title:'结束阅读','primary')}</div>
 </article></div>`+bar();
 let tick=0;
 const sc=$('scrollText'),epoch=readerEpoch;
 sc.onscroll=()=>{
  if(skipScroll||tick)return;
  tick=requestAnimationFrame(()=>{
   tick=0;if(epoch!==readerEpoch||skipScroll)return;
   let low=0,high=s.lines.length-1;
   while(low<high){
    const mid=Math.ceil((low+high)/2);
    if($('r'+mid).getBoundingClientRect().top<=sc.getBoundingClientRect().top+sc.clientHeight*.24)low=mid;
    else high=mid-1;
   }
   if(sc.scrollTop+sc.clientHeight>=sc.scrollHeight-4)low=s.lines.length-1;
   if(low!==pos.l){pos.l=low;progress()}
  })
 };
 scrollToLine()
}
function scrollToLine(){
 const epoch=readerEpoch;
 skipScroll=true;
 const sc=$('scrollText'),r=$('r'+pos.l);
 sc.scrollTop=pos.l===0?0:sc.scrollTop+r.getBoundingClientRect().top-sc.getBoundingClientRect().top-sc.clientHeight*.21;
 requestAnimationFrame(()=>requestAnimationFrame(()=>{if(epoch===readerEpoch)skipScroll=false}))
}
cmd.perform=i=>cmd.read('vn',pos.s,i);
cmd.settings=()=>{
 openPane('阅读设置',`<div class="settings">
 <label>博士代号<input id="nickname" maxlength="18" type="text" value="${esc(prefs.nick)}"></label>
 <label>文字大小<input id="font" type="range" min="15" max="26" value="${prefs.size}"><output id="px">${prefs.size}px</output></label>
 <label>小说背景<select id="paper"><option value="dark">深色</option><option value="light">浅色</option></select></label>
 <label>自动播放速度<select id="speed">${[.75,1,1.25,1.5,2].map(k=>`<option value="${k}">${k} ×</option>`).join('')}</select></label>
 <label>配乐音量<input id="gain" type="range" min="0" max="1" step=".05" value="${prefs.volume}"></label>
 <p>点击画面或按空格键继续。拖动底部进度条定位，书签会保存到当前句。点击高亮人名可查看人物资料。</p>
 ${btn('apply','保存设置','primary')}</div>`,'compact');
 $('paper').value=prefs.light?'light':'dark';$('speed').value=prefs.speed;
 $('font').oninput=()=>$('px').value=$('font').value+'px'
};
cmd.apply=()=>{
 Object.assign(prefs,{nick:$('nickname').value.trim()||'博士',size:+$('font').value,speed:+$('speed').value,light:$('paper').value==='light',volume:+$('gain').value});
 track.volume=prefs.volume;save();cmd.read(screenName,pos.s,pos.l)
};

