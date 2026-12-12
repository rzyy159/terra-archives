from books import *
for i in [19,23,24]:
 h=wiki(byid[17]['links'][i][1],str(i)+'_EP15.html')
 script=html.unescape(h)
 print(i,len(h),[(j,read(C/'stages/17.json')[j]['lines'][0][1] in script) for j in (19,20,21)],flush=True)

