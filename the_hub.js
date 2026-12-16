// THE HUB: túnel de carretera infinito con puertas numeradas. Zona segura de paso hacia otros niveles.
BK.registerLevel({
 id:'the_hub',name:'The Hub',sub:'',lat:8,h:6,lampY:5.2,
 fog:{color:0x2a2622,density:.03},ambient:{color:0x8a7a6a,intensity:.55},lightColor:0xffc070,panelColor:0xffd090,
 textures:()=>BK.tx.concrete({wall:'#7a746c',floor:'#2b2c2e',line:1}),
 generate:(cx,cz,hh,a)=>{if(cz)return{};const x0=(cx*a.CH-.5)*a.S,x1=x0+a.CH*a.S,W=[],L=[],PR=[],DE=[];
  for(let x=Math.ceil(x0/8)*8;x<x1;x+=8)W.push([x+4,-7,0,8],[x+4,7,0,8]);
  for(let x=Math.ceil(x0/12)*12;x<x1;x+=12)L.push([x,0,hh(x,0,1)<.1,1,0]);
  for(let x=Math.ceil(x0/18)*18;x<x1;x+=18){const s=((x/18)&1)?1:-1;PR.push({id:'puerta_num',x,z:s*6.75,label:(Math.abs(Math.round(x/18))+1)+(s>0?'A':'B'),force:true})}
  DE.push([(x0+x1)/2,a.H-.6,-5.5,x1-x0+2,.35,.35,'pipe'],[(x0+x1)/2,a.H-.6,5.5,x1-x0+2,.35,.35,'pipe']);return{walls:W,lights:L,props:PR,decor:DE}},
 exits:[{to:'level1',kind:'door',label:'Level 1',minVisited:0,place:()=>({x:-27,z:-7,r:0,len:2.4})},
  {to:'level2',kind:'door',label:'Level 2',minVisited:0,place:()=>({x:45,z:7,r:0,len:2.4})},
  {to:'level13',kind:'door',label:'Level 13',minVisited:0,place:()=>({x:81,z:-7,r:0,len:2.4})}],
 onEnter:a=>a.toast('The Hub. Las puertas con luz te llevan a otros lugares.',4000)});
