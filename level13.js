// NIVEL 13 — Infinite Apartments: apartamentos sin fin, cálidos y vacíos. Los sin rostro deambulan sin hacerte daño.
const G13=BK.gen.blocks({B:20,N:6,Cw:2.6,hall:.05,maze:.55,lightP:.45,dead:.2,cartel:.3});
BK.registerLevel({
 id:'level13',name:'Level 13',sub:'Infinite Apartments',lat:20,
 fog:{color:0x9a8a74,density:.045},ambient:{color:0xe0cfae,intensity:.62},lightColor:0xffd8a0,panelColor:0xffe2b4,
 textures:()=>BK.tx.office({wall:'#cdb99f',floor:'#7a5a44',ceil:'#ebe5d8'}),
 generate:G13,loot:{count:[4,6],table:{almond:.3,food:.3,med:.2,note:.2}},
 ents:[{id:'faceling',every:[30,70],max:3}],
 exits:[{to:'the_hub',kind:'door',label:'The Hub',minVisited:6,place:a=>BK.gen.exitAt(G13,a,200,320,1)}],
 events:[{every:[60,120],run:a=>a.oddSound()}],onEnter:a=>a.toast('Level 13 — Infinite Apartments',3500)});
