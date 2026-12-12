from fetch import *
hb=gamedata('excel/handbook_info_table')
ch=gamedata('excel/character_table')
roster='可露希尔 逻各斯 阿米娅 魔王 W 伊内丝 赫德雷 暴行 奥达 真言 凯尔希 阿斯卡纶 Mon3tr 维什戴尔 闪灵'.split()
chars={v['name']:k for k,v in ch.items() if v['name'] in roster and k.startswith('char_')}
def pn(n):
 return get('https://prts.wiki/w/'+p.quote('泰拉大典:'+n),n+'_terra.html')
def art(n):return get(media(n),n)
def story(k):
 for root in ['https://raw.githubusercontent.com/Kengxxiao/ArknightsGameData/master/zh_CN/gamedata/story/','https://raw.githubusercontent.com/yuanyan3060/ArknightsGameResource/main/gamedata/story/']:
  if get(root+k+'.txt',k.split('/')[-1]+'.txt'):break
if __name__=='__main__':
 multi(story,[i['storyTxt'] for k in chars.values() for grp in hb['handbookDict'][k]['handbookAvgList'] for i in grp['avgList']])
 multi(art,['头像_'+n+'.png' for n in roster]+['立绘_'+n+'_1.png' for n in roster]+['Npc_doctor.png'])
 multi(pn,'特蕾西娅 特雷西斯 阿米娅 博士 阿斯卡纶 菈玛莲 杜卡雷 血魔大君 孽茨雷 赦罪师 曼弗雷德 疤眼 奥达 尤莉叶 好运 普瑞赛斯 凯尔希 可露希尔 逻各斯 厄尔苏拉 Pith Mantra Ace Scout'.split())
