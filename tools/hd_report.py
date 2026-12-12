from pathlib import Path
import base64
def image(n):
 return 'data:image/png;base64,'+base64.b64encode(Path('cache/'+n+'.png').read_bytes()).decode()
s="""<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>立绘校准报告 · 泰拉档案馆</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#10151a;color:#e9edf0;font:16px/1.8 'Microsoft YaHei',sans-serif}main{max-width:860px;margin:auto;padding:40px 5vw 72px}small{font:13px Consolas,monospace;color:#6adda7;letter-spacing:.16em}h1{margin:0 0 14px;line-height:1.4;font-size:clamp(26px,4vw,42px)}h2{border-left:4px solid #6de2fb;padding-left:14px;margin-top:32px;font-size:20px}p{color:#bcc9d5}b,a{color:#81dcfa}a{display:inline-block}figure{position:relative;margin:18px 0 0;--x:40%;overflow:hidden;touch-action:pan-y}figure img{width:100%;display:block}.old{position:absolute;top:0;left:0;clip-path:inset(0 calc(100% - var(--x)) 0 0)}figure:after{content:'';position:absolute;inset:0 0 0 var(--x);border-left:2px solid #9ee6ff;pointer-events:none}figure span{position:absolute;bottom:12px;left:12px;background:#10171de0;padding:4px 12px;font-size:14px}figure span:last-child{left:auto;right:12px;color:#87edff}input{width:100%;margin:0;height:36px;accent-color:#86e6ff}nav{display:flex;justify-content:space-between;gap:10px}button{font:inherit;background:#223342;border:1px solid #32495a;color:#e5eff8;cursor:pointer;padding:6px 16px}table{width:100%;border-collapse:collapse}td{padding:10px;border-bottom:1px solid #344454}td:first-child{color:#80e3ff;font-weight:bold;white-space:nowrap}summary{cursor:pointer}details img{width:min(390px,100%);margin-top:10px}
</style><main><small>TERRA ARCHIVES　 /　 2.1.0</small><h1>剧情立绘校准报告</h1>
<p>《水月与深蓝之树》 · 平凡即是喜乐 · 第 2 句<br>同一台电脑、同一画面位置。拖动滑块对比两版截图。</p>
<figure id="frame"><img src="AFTER0" alt="校准后的水月"><img class="old" src="BEFORE0" alt="旧版水月的表情错位"><span>旧版</span><span>高清立绘版</span></figure>
<input type="range" id="bar" value="40" min="0" max="100" aria-label="旧版占比"><nav><button onclick="split(100)">看旧版</button><button onclick="split(50)">对比</button><button onclick="split(0)">看新版</button></nav>
<p><a href="terra/read.html?id=34&s=1&l=1&mode=vn">直接打开这一句　↗</a>　　 <a href="terra/index.html">时间轴　↗</a></p>
<details><summary>查看竖屏效果（390 × 844 浏览器模拟）</summary><img src="AFTER1" alt="水月竖屏演出"></details>
<h2>错位的原因</h2>
<p>水月这张底图的原画布为 1024 × 1024，角色显示参数为 900 × 900。旧版按后者换算表情的位置和宽高，导致贴图向右下方偏移。现在先按原画布合并表情与人物，再同步缩放。底图缺失或尺寸异常时不单独显示表情。</p>
<h2>检查范围</h2>
<table><tr><td>88 篇</td><td>共 1,314 个剧情节点引用了坐标有变动的立绘。</td></tr>
<tr><td>7,763 组</td><td>已修正的表情坐标组合。浏览器逐项加载全部 7,939 组，另对 978 张带表情的底图各抽一组进行演出合成。</td></tr>
<tr><td>2 张</td><td>特殊底图为 512 × 512，表情使用 1024 × 1024 的坐标，已单独适配。</td></tr>
<tr><td>2,855 张</td><td>在 2,966 张人物底图与整身差分中，实际像素尺寸提高的数量。其余保留图源尺寸。9 张非正方形素材按原比例显示。</td></tr></table>
<h2>清晰度和限制</h2>
<p>取自 <a href="https://prts.wiki/w/剧情资源概览/人物">PRTS 人物资源</a> 对应的剧情底图，去掉旧版的 720 像素缩图限制，保留原始宽高，以高质量 WebP 保存。可查看<a href="https://torappu.prts.wiki/assets/avg/characters/avg_437_mizukisummer_1/avg_437_mizukisummer_1%241.png">水月原始底图</a>。剧情用表情本身较小，大屏近看仍有像素上限。此轮未批量替换背景、CG 和人物档案独立头像。</p>
<p>自动检查覆盖坐标范围、图像加载、贴合边缘和画布生成。对水月、特殊底图及边缘差异较大的样本另做目视检查。尚未在安卓真机上验证。</p></main>
<script>
const bar=document.querySelector('#bar'),frame=document.querySelector('#frame');
function split(x){bar.value=x;frame.style.setProperty('--x',bar.value+'%');frame.children[2].hidden=x<20;frame.children[3].hidden=x>80}
bar.oninput=()=>split(+bar.value);
frame.onpointerdown=e=>{frame.setPointerCapture(e.pointerId);move(e)};
function move(e){let r=frame.getBoundingClientRect();split(100*(e.clientX-r.left)/r.width)}
frame.onpointermove=e=>{if(frame.hasPointerCapture(e.pointerId))move(e)};
</script></html>"""
for k in ['before0','after0','after1']:s=s.replace(k.upper(),image(k))
Path('立绘校准报告.html').write_text(s,'utf8')

