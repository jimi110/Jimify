// ENTIDADES. Para añadir una: BK.registerEntity({id,name,ai,speed,...,build}) y usarla en el "ents" de un nivel.
// ai: stalker (aparece lejos y desaparece al acercarte) · weep (solo avanza cuando no la miras) · chase (te persigue; shy = retrocede si la miras) · wander (deambula)
// dmg: daño por golpe · rate: segundos entre golpes · fear: cordura que quita · spawn: [dist mín, dist máx] · front: aparece delante de ti
(()=>{const T=THREE,M=(c,o={})=>new T.MeshPhongMaterial({color:c,shininess:8,...o}),E=c=>new T.MeshBasicMaterial({color:c,fog:false}),
 mesh=(geo,mat,x,y,z)=>{const q=new T.Mesh(geo,mat);q.position.set(x,y,z);return q},Bx=(w,h,d)=>new T.BoxGeometry(w,h,d);
 const person=(m,h=1.8,w=.5)=>{const g=new T.Group();g.add(mesh(Bx(w,h*.42,w*.55),m,0,h*.58,0),mesh(new T.SphereGeometry(h*.085,10,8),m,0,h*.88,0),mesh(Bx(w*.4,h*.36,w*.4),m,-w*.22,h*.18,0),mesh(Bx(w*.4,h*.36,w*.4),m,w*.22,h*.18,0),mesh(Bx(w*.18,h*.4,w*.18),m,-w*.6,h*.58,0),mesh(Bx(w*.18,h*.4,w*.18),m,w*.6,h*.58,0));return g};
 const R=BK.registerEntity;
 R({id:'figure',name:'Figura lejana',ai:'stalker',front:true,spawn:[17,21],life:14,build:()=>person(E(0x030201),1.8,.5)});
 R({id:'hound',name:'Sabueso',ai:'chase',shy:true,speed:4.6,sight:26,dmg:12,rate:1,reach:1.3,fear:5,life:150,spawn:[24,34],
  build:()=>{const g=new T.Group(),m=M(0x1c1814);g.add(mesh(Bx(.5,.42,1.1),m,0,.55,0),mesh(Bx(.3,.3,.4),m,0,.72,.7),mesh(Bx(.05,.04,.03),E(0xff3010),-.08,.76,.91),mesh(Bx(.05,.04,.03),E(0xff3010),.08,.76,.91));
   for(const[x,z]of[[-.18,-.4],[.18,-.4],[-.18,.4],[.18,.4]])g.add(mesh(Bx(.1,.4,.1),m,x,.2,z));return g}});
 R({id:'smiler',name:'Sonriente',ai:'weep',speed:3.2,dmg:18,rate:1.2,reach:1.2,fear:9,life:100,spawn:[20,30],bob:.12,
  build:()=>{const g=new T.Group(),em=E(0xf4f0d8),halo=new T.MeshBasicMaterial({color:0,transparent:true,opacity:.6,fog:false});
   g.add(mesh(new T.SphereGeometry(.09,10,8),em,-.26,1.7,0),mesh(new T.SphereGeometry(.09,10,8),em,.26,1.7,0),mesh(new T.SphereGeometry(.75,12,10),halo,0,1.55,-.05));
   const sm=new T.Mesh(new T.TorusGeometry(.36,.035,6,18,Math.PI),em);sm.position.set(0,1.62,0);sm.rotation.z=Math.PI;g.add(sm);return g}});
 R({id:'faceling',name:'Sin rostro',ai:'wander',speed:1,spawn:[20,36],build:()=>person(M(0x8a8a84),1.75,.5)});
 R({id:'skinstealer',name:'Ladrón de piel',ai:'chase',speed:3.4,sight:24,dmg:16,rate:1.2,reach:1.3,fear:7,life:140,spawn:[22,32],build:()=>person(M(0xb59a7a),2.4,.3)});
 R({id:'duller',name:'Apagador',ai:'chase',speed:2.2,sight:18,dmg:10,rate:1,reach:1.3,fear:3,life:120,spawn:[10,16],build:()=>person(M(0x6a6258),1.3,.8)});
 R({id:'clump',name:'Aglomerado',ai:'chase',speed:1.6,sight:20,dmg:8,rate:1,reach:1.2,fear:6,life:120,spawn:[14,22],
  build:()=>{const g=new T.Group(),m=M(0xb98a78);for(let i=0;i<10;i++){const s=.18+Math.random()*.2;g.add(mesh(Bx(s,s,s),m,(Math.random()-.5)*.7,s/2+Math.random()*.5,(Math.random()-.5)*.7))}return g}});
 R({id:'wretch',name:'Desgraciado',ai:'chase',speed:5.2,sight:20,dmg:10,rate:.9,reach:1.2,fear:6,life:120,spawn:[18,28],build:()=>{const g=person(M(0x3a2f2a),1.6,.5);g.rotation.x=.35;return g}});
 R({id:'frostbite',name:'Congelado',ai:'chase',speed:3,sight:20,dmg:9,rate:1,reach:1.3,fear:5,life:120,spawn:[14,24],build:()=>person(M(0xbfe4ff,{emissive:0x2a5a8a}),1.9,.5)});
})();
