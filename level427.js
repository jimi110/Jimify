// NIVEL 427 — arquitectura surrealista que cambia constantemente.
const G427=BK.gen.blocks({B:24,N:8,Cw:3,hall:.3,maze:.4,lightP:.5,dead:.2,cartel:.2});
BK.registerLevel({
 id:'level427',name:'Level 427',sub:'',lat:24,
 fog:{color:0x6a5a88,density:.05},ambient:{color:0xb4a4d8,intensity:.65},lightColor:0xd0b8ff,panelColor:0xe0d0ff,
 textures:()=>BK.tx.office({wall:'#8a7aa8',floor:'#5a4a78',ceil:'#c8c0d8'}),
 generate:G427,loot:{count:[3,5],table:{almond:.3,food:.3,med:.2,note:.2}},
 exits:[{to:'level0',kind:'zone',label:'Level 0',minVisited:5,tint:{fog:0xa89b4c,amb:0xe0d28a},place:a=>a.zoneAt(150,240,1)}],
 events:[{every:[18,36],run:a=>{a.rebuildFar(30);a.sanity(-1)}},{every:[50,110],run:a=>a.oddSound()}],onEnter:a=>a.toast('Level 427',3500)});
