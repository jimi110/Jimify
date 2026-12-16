// NIVEL -1 — Greyscale Halls: pasillos en escala de grises. Sonrientes y sin rostro.
const GM1=BK.gen.blocks({B:24,N:8,Cw:3,hall:.3,maze:.4,lightP:.45,dead:.25,cartel:.1});
BK.registerLevel({
 id:'level_m1',name:'Level -1',sub:'Greyscale Halls',lat:24,mono:true,
 fog:{color:0x9a9a9a,density:.045},ambient:{color:0xd0d0d0,intensity:.7},lightColor:0xffffff,panelColor:0xffffff,
 textures:()=>BK.tx.office({wall:'#b4b4b4',floor:'#8e8e8e',ceil:'#d8d8d8'}),
 generate:GM1,loot:{count:[3,5],table:{almond:.3,food:.3,med:.2,note:.2}},
 ents:[{id:'smiler',every:[80,150],max:1},{id:'faceling',every:[40,90],max:2}],
 exits:[{to:'level0',kind:'door',label:'Level 0',minVisited:6,place:a=>BK.gen.exitAt(GM1,a,260,380,1)}],
 events:[{every:[60,120],run:a=>a.oddSound()}],onEnter:a=>a.toast('Level -1 — Greyscale Halls',3500)});
