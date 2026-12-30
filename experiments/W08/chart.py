from verify import read,P
a=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="650" viewBox="0 0 1200 650"><rect width="1200" height="650" fill="#f8f6ef"/><rect width="1200" height="130" fill="#12343d"/>']
def t(x,y,s,size=21,color='#163943',anchor='start',w=500):
 a.append(f'<text font-family="Arial,sans-serif" font-size="{size}" font-weight="{w}" fill="{color}" x="{x}" y="{y}" text-anchor="{anchor}">{s}</text>')
t(44,44,'ZM-01    /    W08     •     MUJOCO',20,'#fbb275',w=700)
t(44,99,'Did both feet clear the ridge and settle?',40,'white',w=700)
t(44,181,'10 steps per trial',22,w=700)
t(1110,181,'Passed',21,anchor='middle')
for i,x in enumerate(range(105,166,10)):t(370+102*i,181,str(x),21,anchor='middle')
for j,(title,seq) in enumerate([('1 mm  /  no extra damping','no_gyro_{}'),('1 mm  /  W08','ridge_{}'),('1.5 mm  /  W08','medium_{}'),('1.5 mm  /  short stride','slow15_{}'),('2 mm  /  W08','highx_{}')]):
 y=198+68*j
 t(44,y+36,title,21,w=600)
 count=0
 for i,x in enumerate(range(105,166,10)):
  r=read('height2' if j==4 and x==135 else seq.format(x))
  ok=r['accepted'];count+=ok
  color='#087768' if ok else '#f8ddca'
  a.append(f'<rect x="{324+102*i}" y="{y}" width="92" height="57" rx="7" fill="{color}"/>')
  t(370+102*i,y+36,'Pass' if ok else 'Fail',20,'#fff' if ok else '#8b3819','middle',700)
 t(1110,y+36,f'{count} / 7',24,anchor='middle',w=700)
t(44,579,'Columns show ridge center in mm. Each ridge is 10 mm wide. Each cell is one deterministic trial.',20)
t(44,615,'Pass requires contact, full clearance, valid steps, stable stopping and no actuator saturation.',20)
(P/'media'/'positions.svg').write_text(''.join(a)+'</svg>')
