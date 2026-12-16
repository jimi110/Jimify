// THE VOID: no hay suelo. Caes sin fin hasta que algo te devuelve a otro lugar.
BK.registerLevel({
 id:'void',name:'The Void',sub:'',lat:24,void:{after:35,to:'level1'},
 fog:{color:0x000000,density:.02},ambient:{color:0x101010,intensity:.1},
 textures:()=>({wall:null,floor:null,ceil:null}),generate:()=>({}),exits:[],
 onEnter:a=>a.toast('No hay suelo.',4000)});
