// NIVEL 0.3 — The Icy Rooms: escarcha, frío y congelados. El calor de las lámparas encendidas te protege.
const G03=BK.gen.blocks({B:24,N:8,Cw:3,hall:.2,maze:.5,lightP:.4,dead:.3,cartel:.1});
BK.registerLevel({
 id:'level0_3',name:'Level 0.3',sub:'The Icy Rooms',lat:24,h:2.4,cold:true,
 fog:{color:0xbcd8ec,density:.06},ambient:{color:0xc8e0f0,intensity:.7},lightColor:0xe8f4ff,panelColor:0xf0f8ff,
 textures:()=>BK.tx.office({wall:'#b9cfdc',floor:'#9fb7c6',ceil:'#dfe9ef',frost:10}),
 generate:G03,loot:{count:[3,5],table:{almond:.3,food:.34,med:.2,note:.16}},
 ents:[{id:'frostbite',every:[60,120],max:2}],
 exits:[{to:'level0',kind:'zone',label:'Level 0',minVisited:5,tint:{fog:0xa89b4c,amb:0xe0d28a},place:a=>a.zoneAt(150,240,1)},
  {to:'level1',kind:'door',label:'Level 1 · Habitable Zone',minVisited:8,place:a=>BK.gen.exitAt(G03,a,260,380,2)}],
 events:[{every:[60,120],run:a=>a.oddSound()}],onEnter:a=>a.toast('Level 0.3 — The Icy Rooms. Acércate a las lámparas encendidas para entrar en calor.',5000)});
