"""Build a standalone offline index.html using only the Python standard library."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
def read(name):
    return (root / name).read_text(encoding='utf-8')

catalog = json.loads(read('catalog.json'))
entries = catalog['items']
images = read('images.js')
assert len({row['id'] for row in entries}) == len(entries)
for row in entries:
    assert row['cast'] and row['links'] and row['art'] in images
    assert all(len(link) == 2 and link[1] for link in row['links'])
    if row['cat'] == '集成战略':
        assert len(row['links']) == 1 + len(row['end'])
payload = json.dumps(catalog, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
data = 'const {items,heroes}=' + payload + ';' + images
html = (read('page.html').replace('/*DATA*/', data)
        .replace('/*JS*/', read('app.js')).replace('/*CSS*/', read('style.css')))
(root.parent / 'index.html').write_text(html, encoding='utf-8')
print(len(entries), 'stories,', sum(len(e['links']) for e in entries), 'reading links')
