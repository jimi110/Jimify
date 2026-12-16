// NIVEL 0.2 — Remodeled Mess: Level 0 en obras, paredes de yeso a medio acabar. Apagadores y aglomerados.
const G02=BK.gen.blocks({B:24,N:8,Cw:3,hall:.25,maze:.4,lightP:.5,dead:.25,cartel:.3});
BK.registerLevel({
 id:'level0_2',name:'Level 0.2',sub:'Remodeled Mess',lat:24,
 fog:{color:0xb4b09c,density:.04},ambient:{color:0xd8d4c0,intensity:.72},lightColor:0xfff8e0,panelColor:0xfffbea,
 textures:()=>BK.tx.office({wall:'#cfcdc4',floor:'#a8a290',ceil:'#e2ded0',peel:8}),
 generate:G02,loot:{count:[4,6],table:{almond:.3,food:.28,med:.2,note:.22}},
 ents:[{id:'duller',every:[60,110],max:2},{id:'clump',every:[90,160],max:1}],
 exits:[{to:'level0',kind:'zone',label:'Level 0',minVisited:5,tint:{fog:0xa89b4c,amb:0xe0d28a},place:a=>a.zoneAt(150,240,1)},
  {to:'level1',kind:'door',label:'Level 1 · Habitable Zone',minVisited:8,place:a=>BK.gen.exitAt(G02,a,260,380,2)}],
 events:[{every:[60,120],run:a=>a.oddSound()}],onEnter:a=>a.toast('Level 0.2 — Remodeled Mess',3500)});
