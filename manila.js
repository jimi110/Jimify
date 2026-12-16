// THE MANILA ROOM: sala segura y diminuta. Una puerta vuelve al Nivel 0; la pared que parpadea lleva al Nivel 1.
BK.registerLevel({
 id:'manila',name:'The Manila Room',sub:'',lat:8,spawn:[0,-.6],
 fog:{color:0xb8a77a,density:.03},ambient:{color:0xe8d9a8,intensity:.9},lightColor:0xfff0c0,panelColor:0xfff4d0,
 textures:()=>BK.tx.office({wall:'#d9c48e',floor:'#b09a68',ceil:'#e6dcc0'}),
 generate:(cx,cz)=>cx||cz?{}:{walls:[[0,-3,0,6.3],[0,3,0,6.3],[-3,0,1,6.3],[3,0,1,6.3]],solids:[[0,1.7,2.2,.9,.8,'wood']],lights:[[0,0,false,1,0]],props:[{id:'guia_manila',x:0,z:1.7,force:true}]},
 exits:[{to:'level0',kind:'door',label:'Level 0',minVisited:0,place:()=>({x:-3,z:0,r:1,len:2.4})},
  {to:'level1',kind:'wall',label:'Level 1 · Habitable Zone',minVisited:0,place:()=>({x:3,z:0,r:1,len:2.4})}],
 onEnter:a=>a.toast('The Manila Room. Aquí estás a salvo.',4000)});
