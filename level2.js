// NIVEL 2 — Pipe Dreams: pasillos largos, calurosos y llenos de tuberías. Hostil: sonrientes, sabuesos, ladrones de piel y desgraciados.
const G2=BK.gen.blocks({B:24,N:8,Cw:2.6,hall:0,maze:.7,lightP:.3,dead:.4,pipes:true,cartel:.05});
BK.registerLevel({
 id:'level2',name:'Level 2',sub:'Pipe Dreams',lat:24,h:3,hot:true,
 fog:{color:0x6a3a24,density:.05},ambient:{color:0xc88a5a,intensity:.6},lightColor:0xffa060,panelColor:0xffb070,
 textures:()=>BK.tx.concrete({wall:'#7d6a5c',floor:'#4a3f38'}),
 generate:G2,loot:{count:[3,5],table:{almond:.4,food:.26,med:.2,note:.14}},
 ents:[{id:'smiler',every:[70,130],max:1},{id:'hound',every:[80,140],max:1},{id:'skinstealer',every:[100,180],max:1},{id:'wretch',every:[100,180],max:1}],
 exits:[{to:'level1',kind:'zone',label:'Level 1',minVisited:5,tint:{fog:0x5a6066,amb:0x9aa2aa},place:a=>a.zoneAt(150,240,1)},
  {to:'the_hub',kind:'door',label:'The Hub',minVisited:8,place:a=>BK.gen.exitAt(G2,a,260,380,2)}],
 events:[{every:[60,120],run:a=>a.oddSound()}],onEnter:a=>a.toast('Level 2 — Pipe Dreams. Hace calor: la sed baja el doble de rápido.',5000)});
