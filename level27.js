// NIVEL 27 — Woodrooms: salas forradas de madera, cálidas y silenciosas.
const G27=BK.gen.blocks({B:24,N:8,Cw:3,hall:.35,maze:.45,lightP:.5,dead:.15,cartel:.15});
BK.registerLevel({
 id:'level27',name:'Level 27',sub:'Woodrooms',lat:24,
 fog:{color:0x6a4a2c,density:.045},ambient:{color:0xd8b078,intensity:.6},lightColor:0xffb060,panelColor:0xffc888,
 textures:()=>BK.tx.wood(),
 generate:G27,loot:{count:[4,6],table:{almond:.3,food:.3,med:.22,note:.18}},
 exits:[{to:'level0',kind:'door',label:'Level 0',minVisited:6,place:a=>BK.gen.exitAt(G27,a,260,380,1)}],
 events:[{every:[60,120],run:a=>a.oddSound()}],onEnter:a=>a.toast('Level 27 — Woodrooms',3500)});
