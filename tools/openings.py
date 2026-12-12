from video import *
paths=sorted({r.lower()for x in read(C/'supplement-audit.json')['video'] for r in re.findall('(?i)video/[^"]+?mp4',txt(x))})
if __name__=='__main__':
 def fetch(path):
  if (T/path).is_file():return
  one(path.rsplit('/',1)[0]+'/'+path.rsplit('/',1)[1][:-4].upper()+'.mp4')
 batch(fetch,paths,4)
 print('available',sum((T/x).is_file()for x in paths),len(paths))

