"""Measure every expression against the outer edge of its native texture.
The old extent is reconstructed from the original character table, not the corrected index."""
from hd_fetch import *
sys.path.insert(0,'cache/vision')
import numpy as np,cv2,csv
cv2.setNumThreads(1)
def load(path):
 im=cv2.imdecode(np.frombuffer(path.read_bytes(),np.uint8),cv2.IMREAD_UNCHANGED)
 if im.shape[2]==4:
  a=im[:,:,3:4].astype('float32')/255
  im=(im[:,:,:3]*a+96*(1-a)).astype('uint8')
 return cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
def run():
 sp=json.loads((T/'portraits.js').read_text('utf8').split('=',1)[1].strip(';\n '))
 src=dict(data())
 groups=collections.defaultdict(list)
 for i,a in enumerate(sp):
  if len(a)>1:groups[a[0]].append((i,a))
 def test(pair):
  key,specs=pair
  file=HD/(key+'.webp')
  if not file.exists():return []
  base=load(file)
  H,W=base.shape
  tag=src[key].split('/')[2]
  orig=actors[tag.lower()]['size']
  if W==512 and H==512:base=cv2.resize(base,(1024,1024));W=H=1024
  rows=[]
  for i,(_,face,x,y,w,h,*_) in specs:
   if w<=0 or h<=0:print('empty',tag);continue
   patch=load(pathfor('faces',face))
   patch=cv2.resize(patch,(w,h),interpolation=cv2.INTER_AREA)
   def error(region):
    if not region.size:return 255.
    if region.shape!=patch.shape:region=cv2.resize(region,(w,h))
    diff=cv2.absdiff(patch,region)
    return round(np.concatenate([diff[:3,:].ravel(),diff[-3:,:].ravel(),diff[:,0:3].ravel(),diff[:,-3:].ravel()]).mean().item(),2)
   oldx=W/orig['x'];oldy=H/orig['y']
   v=error(base[y:y+h,x:x+w])
   old=error(base[round(y*oldy):round((y+h)*oldy),round(x*oldx):round((x+w)*oldx)])
   rows.append((i,key,tag,W,H,int(orig['x']),int(orig['y']),x,y,w,h,old,v))
  return rows
 with cf.ThreadPoolExecutor(4)as pool:
  rows=[r for part in pool.map(test,groups.items()) for r in part]
 with (C/'seams.csv').open('w',newline='',encoding='utf-8-sig')as out:
  cw=csv.writer(out);cw.writerow('id key actor width height oldWidth oldHeight x y w h oldEdge newEdge'.split());cw.writerows(rows)
 print('groups',len(set(r[1]for r in rows)),'of',len(groups),'faces',len(rows),'affected',sum(r[3:5]!=r[5:7]for r in rows),'affected groups',len(set(r[1]for r in rows if r[3:5]!=r[5:7])))
 print('MAE percentiles',np.percentile(np.array([r[-2:]for r in rows]),[50,90,99,100],axis=0))
 print('outliers',sum(r[-1]>15 for r in rows),sorted(rows,key=lambda v:-v[-1])[:5])
 print('mizuki',[r for r in rows if r[0]==1817])
if __name__=='__main__':run()
