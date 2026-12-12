from raw import *
npcs={'特雷西斯':1297,'特蕾西娅':1296,'血魔大君':410,'曼弗雷德':404,'博士':1360,'普瑞赛斯':'083','疤眼':1294,'尤莉叶':1299,'好运':1305,'菈玛莲':1071,'Ace':1309,'Scout':1311,'Pith':1310,'赦罪师':654,'厄尔苏拉':1067,'孽茨雷':420,'老师':1308,'阿米娅':1295,'曼弗雷德幼':1302,'奥达幼':1303,'奥达医生':499}
def npcname(v):return 'Avg_avg_npc_'+(v if isinstance(v,str) else str(v)+'_1-1$1')+'.png'
if __name__=='__main__':multi(art,[npcname(v) for v in npcs.values()])
