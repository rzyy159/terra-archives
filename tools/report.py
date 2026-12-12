from books import *
import csv
vs=read(C/'volumes.json')
lengths=read(C/'retell-count.json')
sections=read(C/'recap-sections.json')
assert set(lengths)==set(sections)==set(vs)
assert len(vs)==len(catalog)==116
people=json.loads((T/'profiles.js').read_text('utf8').split('=',1)[1].strip(';\n '))
names={a for person in people for a in [person['name'],*person['aliases']]}
rows=[]
for t in catalog:
 k=str(t['id'])
 v=vs[k]
 assert v['count']==len(t['links'])
 assert (T/f'books/{k}.js').exists()
 cast='、'.join(n for n,role in t['cast'])
 assert all(n in names for n,role in t['cast'])
 rows.append([t['cat'],t['label'],t['name'],t['date'],t['place'],v['count'],v['rows'],v['count'],'已扩写'if k in lengths else'待扩写',cast,v['video'],'terra/read.html?id='+k,sections[k],lengths[k]])
fields=['类别','标识','篇章','时间或分支','地点','节点','文本行','分节梗概','连贯回顾','重点人物','过场视频','本地路径','回顾段数','回顾正文汉字数']
with open('逐篇验收清单.csv','w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f);w.writerow(fields);w.writerows(rows)
head="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>泰拉档案馆 · 逐篇验收清单</title>
<style>
*{box-sizing:border-box}body{background:#10151a;color:#e3e6e7;margin:0;font:15px/1.65 "Microsoft YaHei UI",sans-serif}main{max-width:1270px;margin:auto;padding:42px 4vw 7vh}a{color:inherit;text-decoration:none}a:hover,a:focus-visible{color:#63dcfe;text-decoration:underline}header{border-left:4px solid #66d6f5;padding:0 22px;margin:4px 0 24px}small{color:#8cdcf4;font:12px/1.6 Consolas,monospace;letter-spacing:.16em}h1{font-size:clamp(24px,3.7vw,40px);margin:3px 0;letter-spacing:.05em}strong,b{color:#8fdcf2}p,details{color:#b3bfc9}summary{cursor:pointer;color:#e5e8eb}.bar{display:flex;flex-wrap:wrap;align-items:center;gap:9px;margin:28px 0 14px}input,select,.go{font:inherit;padding:10px 13px;background:#202b33;color:#f0f3f5;border:1px solid #40505c;border-radius:2px;min-width:0}input{flex:1 1 235px}.go{background:#94e2fa;color:#071827;font-weight:bold}.go:hover{color:#071827}table{width:100%;border-collapse:collapse;text-align:left;font-variant-numeric:tabular-nums}th{background:#26333e;position:sticky;top:0;font-size:13px;font-weight:500;white-space:nowrap}td,th{padding:11px 10px;border-bottom:1px solid #34414c}tr:nth-child(even){background:#181f25}tr:hover{background:#26333e}td div{font-size:12px;color:#92a2b2}td a{font-weight:bold;font-size:16px}td:nth-child(n+4){text-align:right}th:nth-child(n+4){text-align:right}td:last-child,td:first-child{white-space:nowrap}.wait{color:#e9c48f}#info{margin-bottom:12px;font-size:14px;color:#a8b8c4}
@media(max-width:760px){main{padding:24px 4vw}th{display:none}tr:not([hidden]){display:grid;grid-template-columns:repeat(4,1fr);gap:3px 8px;padding:12px 8px;border-bottom:1px solid #38444e}td{padding:0;border:0;font-size:13px}td:nth-child(-n+3){grid-column:1/-1}td:nth-child(3) div{display:inline;margin-left:8px}td:nth-child(n+4){text-align:left}td:nth-child(n+4):before{content:attr(data-field);display:block;color:#95a7b4;font-size:12px;margin-top:6px}input{flex-basis:100%}.go{flex-grow:1;text-align:center}select{flex:auto}}
</style><main><header><small>TERRA ARCHIVES　/　2026.12.12</small><h1>逐篇验收清单</h1>明日方舟　·　典藏版　/　2.3.0</header>
<p>点击篇名打开章节目录，点击回顾段数直接读剧情。共 <b>116 篇</b>、<b>@sections 段</b>，回顾正文约 <b>@words 万字</b>。集成战略的互斥结局独立列出。</p>
<details><summary>收录口径与已知限制</summary><p>以这版时间轴列出的 116 篇为范围。节点按行动前后、幕间和结局分别统计，含 4 个纯视频节点。文本行包含台词、旁白、选项和字幕。每个节点可查看剧情梗概或过场导读。缺少原始简介时使用整理的回顾、分支说明或过场导读。文本行数不含补充档案、人物资料、模组和密录。</p>
<p>人物库含 @people 个索引条目，其中 @bios 份收录人物关系，共收录 446 份干员资料、403 篇密录和 921 条模组故事及证章说明。90 篇附有补充档案。重要人物可查看生平与关系，部分人物只有身份、关联剧情和出场索引。出场由台词名、别名及人工标注生成，重名或代称可能误配。部分头像用关联场景代替。时间跨度和跨篇先后含推定，剧情演出采用静态场景与立绘切换。</p>
<p>资料核对可查 <a href="https://prts.wiki/w/剧情一览">PRTS 剧情一览 ↗</a> 和 <a href="https://github.com/Kengxxiao/ArknightsGameData">国服数据仓库 ↗</a>。外部资料需要联网。剧情、美术与声音权利归原权利人所有。</p></details>
<div class="bar"><input id="q" placeholder="检索篇名、地点或重点人物" aria-label="检索"><select id="kind" aria-label="类别"><option value="">全部类别</option><option>主线</option><option>活动</option><option>故事集</option><option>集成战略</option></select><a class="go" href="terra/index.html">打开时间轴　→</a></div>
<div id="info" aria-live="polite"></div><table><thead><tr><th>类别</th><th>篇章 / 重点人物</th><th>时间 / 地点</th><th>节点</th><th>文本行</th><th>分节梗概</th><th>连贯回顾</th></tr></thead><tbody>"""
head=head.replace('@sections',str(sum(sections.values()))).replace('@words',str(round(sum(lengths.values())/10000,2))).replace('@people',str(len(people))).replace('@bios',str(sum(bool(p['relations'])for p in people)))
counts=read(C/'supplement-audit.json')['counts']
for r in rows:
 k=r[11].split('=')[-1]
 a,b,c,d,e,n,t,s,l,m,v,url,parts,words=[html.escape(str(x))for x in r]
 supp=f'<div><a href="{url}&amp;page=supp">补充档案 · {counts[k]} 条</a></div>'if k in counts else ''
 head+=f'<tr data-kind="{a}" data-long="{l}" data-n="{n}" data-lines="{t}" data-s="{s}"><td>{a}<div>{b}</div></td><td><a href="{url}">{c}　↗</a><div>{m}</div></td><td>{d}<div>{e}</div></td><td data-field="节点">{n}</td><td data-field="文本行">{int(t):,}</td><td data-field="梗概">{s}</td><td data-field="连贯回顾"><a href="{url}&amp;page=recap">{parts} 段</a><div>{words} 字</div>{supp}</td></tr>'
head+='''</tbody></table></main><script>
const $=id=>document.getElementById(id);
function filter(){
let count=0,n=0,t=0,s=0;
for(const tr of document.querySelectorAll('tbody tr')){
const r=tr.dataset;
tr.hidden=!!(($('kind').value&&$('kind').value!==r.kind)||!tr.textContent.toLowerCase().includes($('q').value.trim().toLowerCase()));
if(!tr.hidden){count++;n+=+r.n;t+=+r.lines;s+=+r.s}
}
$('info').textContent=count?count+' 篇　 /　'+n.toLocaleString()+' 个节点　 /　'+t.toLocaleString()+' 行文本　 /　'+s.toLocaleString()+' 条分节梗概':'没有符合条件的篇章，可清空检索或切换类别。'
}
document.addEventListener('input',filter);window.addEventListener('pageshow',filter);filter();
</script></html>'''
Path('逐篇验收清单.html').write_text(head,'utf8')
print(len(rows),len(lengths),sum(x[6]for x in rows))

