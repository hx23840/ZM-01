from visuals import *
start(870)
label(56,52,'ZM-01     /     G1     •     I02 + Q03     /     ST-3250-C001',19,green,700)
label(56,115,'单轴台架要测输出轴上的扭矩',42,ink,700)
label(56,157,'Single-axis measurement concept   /   Not a fabrication drawing',22,gray)
path([78,1360],[328,328],gray,1.5,'8 8')
rect(110,322,1200,12,ink)
for x,w,title,sub,c in [(107,178,'试件','C001',ink),(321,105,'联轴器','Coupling',gray),(463,202,'双向扭矩计','Torque sensor',green),(708,145,'编码器','Encoder',green),(896,112,'支承','Bearing',gray),(1052,264,'加载机','Dynamometer',ink)]:
 rect(x,274,w,108,c);label(x+w/2,318,title,23,'white',700,'middle');label(x+w/2,350,sub,18,'white',400,'middle')
 if x!=321:rect(x+13,382,w-26,18,line)
rect(88,400,1251,9,ink)
for x,w,label1 in [(107,178,'端电压 · 电流 · 温度'),(463,390,'轴扭矩 · 角度 · 转速'),(1052,264,'双向制动 · 回灌吸收')]:
 label(x+w/2,230,label1,20,ink,600,'middle');path([x+w/2]*2,[241,266],gray,2)
for x in [196,564,780]:
 path([x,x],[410,468],green,2);dot(x,468,green)
path([196,780],[468]*2,green,2)
rect(90,488,790,100,'#d9ece6');label(115,528,'共同触发  /  Shared clock',25,green,700)
label(115,565,'≥ 2 kHz 原始数据     →     1 kHz 同步对照     •     保留原始总线帧',20)
rect(906,488,432,100,'#f6e4dc');label(931,528,'双端失能  /  Dual disable',23,red,700)
label(931,565,'硬件急停 · 防护罩 · 机械限位',20,ink)
rect(56,624,1328,1,line)
label(56,677,'右膝的两个同步仿真工况  /  Two synchronized W15 simulation points',25,ink,700)
for x,k,v in [(60,'峰值时刻   •   Peak torque','+0.068 rad/s     −1.476 N·m'),(742,'高速时刻   •   Top speed','−3.010 rad/s     −0.277 N·m')]:
 label(x,724,k,19,gray);label(x,771,v,30,green,700)
label(57,831,'概念示意，未上电。实测前需完成防护与量程评审。   /   Unpowered. Review fixture ratings and safeguards first.',19,gray)
end('rig')
