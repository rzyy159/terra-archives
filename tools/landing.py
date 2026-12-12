from books import *
src=Path('src')
def file(n):return(src/n).read_text('utf8')
app=file('app.js')
app=app[:app.index(' let e=find(id);')]+""" const e=find(id);if(!e)return;
 prefs.history=[id,...prefs.history.filter(n=>n!==id)];save();
 launch(id);
}
"""+app[app.index('function filterBox()'):]
app=app.replace('干员密录、模组与联动外部作品未逐条收录。','档案馆另收录干员档案与密录。模组与联动外部作品未逐条收录。').replace('原文与图源链接需要联网。','阅读原文、看图与听配乐可离线完成。打开外部资料来源需要联网。')
app=app.replace("e.label:'')+'</b>","e.label:'')+'</b>")
app=app.replace("e.date+'</span>'","e.date+'</span><small class=\"rows\">'+e.links.length+' 节</small>'")
app=app.replace('function toList(){','function toList(){')
app=app.replace("if(modal.open)actions(find(id));else render();","render();")
app=app.replace("const src=f=>images[f];","const src=f=>images[f];")
app=app.replace('modal.onclose=','modal.onclose=')
app+=r"""
function launch(id,page='home'){
 try{sessionStorage.setItem('terra.restore',JSON.stringify({mode,cat,series,readFilter,reverse,word:input.value,y:scrollY}))}catch{}
 location.href='read.html?id='+id+'&page='+page
}
function restore(){
 let last=null,state;
 try{last=JSON.parse(localStorage.getItem('terra.continue'));state=JSON.parse(sessionStorage.getItem('terra.restore'));sessionStorage.removeItem('terra.restore')}catch{}
 if(last&&find(last.id))$('resume').innerHTML='<button onclick="launch('+last.id+',\'resume\')">'+icon('book',17)+'继续阅读　'+esc(find(last.id).name)+' · '+esc(last.code)+'</button>';
 if(state){({mode,cat,series,readFilter,reverse}=state);input.value=state.word;render();requestAnimationFrame(()=>scrollTo(0,state.y))}
}
restore();
window.addEventListener('pageshow',e=>{if(e.persisted){try{Object.assign(prefs,JSON.parse(localStorage.getItem('terra-v1')||'{}'))}catch{}render();restore()}});
window.terraBack=()=>{if(modal.open){modal.close();return true}if(mode||cat||input.value||series||readFilter){reset();return true}return false};
"""
css=file('style.css')+"""
.access{display:flex;gap:12px;margin-top:24px;flex-wrap:wrap}
.access button{display:flex;align-items:center;gap:9px;border:1px solid #c2daea73;background:#0b131dcc;color:#eef7ff;padding:9px 18px;font-size:14px;font-weight:600}
.access button:first-child:hover,.access #resume button{color:#092333;background:var(--a)}
.access #resume:empty{display:none}
.rows{font:12px var(--mono);color:#adb9c5}.cover{padding-bottom:30px}
@media(max-width:700px){.access{gap:8px;margin-top:17px}.access button{font-size:12px;padding:7px 10px;gap:5px}.access #resume{width:100%}.access #resume button{max-width:100%;white-space:nowrap;text-overflow:ellipsis;overflow:hidden}.cover{padding-bottom:24px}}
"""
html=file('page.html').replace('<div class="slider">','''<div class="access"><span id="resume"></span><button onclick="launch(2,'cast')"><i data-icon="user"></i>人物资料库</button><button onclick="launch(2,'shelf')"><i data-icon="bookmark"></i>全部书签</button><button onclick="launch(2,'global')"><i data-icon="search"></i>全文检索</button></div><div class="slider">''')
data='const {items,heroes}='+file('catalog.json').replace('</','<\\/')+';'+file('images.js')
(T/'index.html').write_text(html.replace('/*DATA*/',data).replace('/*JS*/',app).replace('/*CSS*/',css),'utf8')
h=(B/'index.html').read_text('utf8').replace('<script src="story.js"></script>','''<link rel="stylesheet" href="terra.css">
<script src="directory.js"></script>
<script>
const args=new URLSearchParams(location.search);
const volumeId=Number(args.get("id")) in VOLUMES?Number(args.get("id")):2;
window.RECORDS={};
function include(path){document.write('<script src="'+path+'.js"><\\/script>')}
include("books/"+volumeId);
if((volumeId>=32&&volumeId<=38)||(volumeId>=12&&volumeId<=15))include("books/extra"+volumeId);
</script>
<script src="portraits.js"></script><script src="profiles.js"></script>''').replace('<script src="people/people.js"></script>','<script src="retelling.js"></script>').replace('<script src="library.js"></script>','<script src="library.js"></script><script src="shelves.js"></script>')
(T/'read.html').write_text(h,'utf8')

