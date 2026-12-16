// NIVEL 0.1 — Zenith Station: ruinas rojizas con luz roja tenue. Sabuesos, sonrientes y ladrones de piel.
const G01=BK.gen.blocks({B:24,N:8,Cw:3,hall:.3,maze:.4,lightP:.35,dead:.45,hallDead:.4,red:1,cartel:.1});
BK.registerLevel({
 id:'level0_1',name:'Level 0.1',sub:'Zenith Station',lat:24,h:2.8,
 fog:{color:0x3a1a16,density:.055},ambient:{color:0x7a4038,intensity:.5},lightColor:0xff4a30,panelColor:0xff6a48,
 textures:()=>BK.tx.office({wall:'#7a463e',floor:'#4f2c28',ceil:'#8a746c',mold:2,peel:3}),
 generate:G01,loot:{count:[3,5],table:{almond:.3,food:.28,med:.24,note:.18}},
 ents:[{id:'hound',every:[60,120],max:1},{id:'smiler',every:[80,150],max:1},{id:'skinstealer',every:[120,220],max:1}],
 exits:[{to:'level0',kind:'zone',label:'Level 0',minVisited:5,tint:{fog:0xa89b4c,amb:0xe0d28a},place:a=>a.zoneAt(150,240,1)},
  {to:'level1',kind:'door',label:'Level 1 · Habitable Zone',minVisited:8,place:a=>BK.gen.exitAt(G01,a,260,380,2)}],
 events:[{every:[60,120],run:a=>a.oddSound()}],onEnter:a=>a.toast('Level 0.1 — Zenith Station',3500)});
