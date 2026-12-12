from pathlib import Path
s=Path('index.html').read_text('utf8')
s=s.replace('<div class="over"><b></b> RHODES ISLAND <span>//</span> STORY ARCHIVE</div>','<div class="over"><a style="font-size:15px" href="index.html">‹　返回巴别塔</a> <span>//</span> STORY ARCHIVE</div>')
s=s.replace('function openStory(id){','function openStory(id){if(id===75){location.href="index.html";return}')
Path('babel/timeline.html').write_text(s,'utf8')
