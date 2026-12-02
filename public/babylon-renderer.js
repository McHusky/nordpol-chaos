import {winterDetails,burstParticles} from './visuals.js';
import {Mesh as Geometry,gift,star,ornament,cargo,worldRoofs,toyMesh,bouncePad,elf} from './engine.js';
import {inside} from './world-layout.js';
import {avatarMeshes,avatarParts,COLORS,HATS,SKINS} from './avatar.js';
const ITEMS=['gift','toy','ornament','cookie','dough','snow',...['red','green','blue'].flatMap(c=>['toy-'+c,'gift-'+c]),...['red','blue','gold'].map(c=>'ornament-'+c)];
const capacity=key=>key.startsWith('elf:')?256:key.startsWith('far:')?128:key==='shot'||key==='present'?512:key.startsWith('confetti:')?256:160;
const QUALITY={low:{scale:1.65,snow:24,lod:19,fx:50},medium:{scale:1.15,snow:75,lod:32,fx:100},high:{scale:1,snow:140,lod:42,fx:140}};
// Babylon owns the persistent GPU buffers. Geometry is generated once per model,
// never once per player per frame. Thin instances batch actors by color and pose.
export class BabylonRenderer {
 constructor(canvas){
  const B=this.B=globalThis.BABYLON;if(!B?.Engine)throw Error('Babylon.js asset missing');
  this.canvas=canvas;this.engine=new B.Engine(canvas,true,{preserveDrawingBuffer:false,stencil:false,powerPreference:'high-performance'},false);
  this.scene=new B.Scene(this.engine);this.scene.useRightHandedSystem=true;
  this.scene.clearColor=new B.Color4(.24,.39,.61,1);this.scene.fogMode=B.Scene.FOGMODE_LINEAR;this.scene.fogColor=new B.Color3(.61,.74,.85);this.scene.fogStart=45;this.scene.fogEnd=115;
  this.scene.skipPointerMovePicking=true;this.scene.autoClear=true;
  this.camera=new B.FreeCamera('third-person',new B.Vector3(18,12,22),this.scene);this.camera.minZ=.12;this.camera.maxZ=220;this.camera.fov=Math.PI/3;this.scene.activeCamera=this.camera;
  const sky=this.sky=new B.HemisphericLight('winter sky',new B.Vector3(-.4,.85,.35),this.scene);sky.intensity=.9;sky.groundColor=new B.Color3(.42,.52,.65);
  this.material=new B.StandardMaterial('vertex colors',this.scene);this.material.diffuseColor=new B.Color3(1,1,1);this.material.specularColor=new B.Color3(.10,.10,.10);this.material.specularPower=48;this.material.backFaceCulling=false;
  const sun=this.sun=new B.DirectionalLight('winter sun',new B.Vector3(-.6,-1,.4),this.scene);sun.intensity=.35;sun.diffuse=new B.Color3(1,.88,.72);
  // Local indoor lighting is bounded to the appropriate building meshes by range.
  for(const x of [-34,34]){const light=new B.PointLight('workshop light '+x,new B.Vector3(x,4.6,-25),this.scene);light.diffuse=new B.Color3(1,.82,.59);light.intensity=.55;light.range=21;}
  this.scene.ambientColor=new B.Color3(.12,.13,.17);
  this.roofs=worldRoofs().map(([b,g])=>{const mesh=this.mesh('roof-'+b[0],g);mesh.freezeWorldMatrix();return [b,mesh];});
  // The sky uses two small unlit translucent ribbons; the entire decoration is generated once.
  const aurora=new Geometry();for(let band=0;band<2;band++)for(let i=0;i<44;i++){
   const point=(j,top)=>{const a=j/44*Math.PI*1.4-Math.PI*.2,x=Math.cos(a)*99,z=Math.sin(a)*99,y=32+band*7+Math.sin(a*4+band)*7+(top?9+Math.sin(a*7)*4:0);return [x,y,z];};
   aurora.quad(point(i,false),point(i+1,false),point(i+1,true),point(i,true),band?'#89b9fa':'#4de0b0');}
  this.aurora=this.mesh('aurora',aurora);const am=new B.StandardMaterial('aurora glow',this.scene);am.disableLighting=true;am.emissiveColor=new B.Color3(.65,1,.85);am.alpha=.42;am.backFaceCulling=false;this.aurora.material=am;this.aurora.isPickable=false;this.aurora.freezeWorldMatrix();
  this.groups=new Map();this.mode='Babylon.js';
  const details=winterDetails();for(const key of ['wood','snow']){const mesh=this.mesh('detail-'+key,details[key]);mesh.freezeWorldMatrix();}
  const lm=new B.StandardMaterial('warm festive emission',this.scene);lm.disableLighting=true;lm.diffuseColor=new B.Color3(.85,.85,.85);lm.emissiveColor=new B.Color3(.16,.10,.05);lm.specularColor=B.Color3.Black();
  this.lightDecor=this.mesh('festive-lights',details.lights);this.lightDecor.material=lm;this.lightDecor.freezeWorldMatrix();
  const mm=new B.StandardMaterial('moon emission',this.scene);mm.disableLighting=true;mm.emissiveColor=new B.Color3(.35,.38,.48);this.moon=this.mesh('moon-stars',details.moon);this.moon.material=mm;this.moon.freezeWorldMatrix();
  // Optional bloom only on high quality. It is not required for gameplay.
  try{if(B.GlowLayer){this.glow=new B.GlowLayer('festive glow',this.scene,{mainTextureRatio:.5,blurKernelSize:32});this.glow.intensity=.45;this.glow.addIncludedOnlyMesh(this.lightDecor);this.glow.addIncludedOnlyMesh(this.moon);this.glow.addIncludedOnlyMesh(this.aurora);}}catch(e){console.warn('Glow unavailable',e.message);}
  this.setQuality('medium');
  for(const [key,g] of avatarMeshes())this.batch(key,g);
  const shadow=this.groups.get('elf:shadow').mesh,positions=shadow.getVerticesData(B.VertexBuffer.PositionKind),colors=shadow.getVerticesData(B.VertexBuffer.ColorKind);
  for(let i=0;i<positions.length/3;i++){const x=positions[i*3],z=positions[i*3+2],a=Math.max(0,1-Math.hypot(x/.57,z/.45));colors[i*4]=.13;colors[i*4+1]=.20;colors[i*4+2]=.29;colors[i*4+3]=a*.42;}
  shadow.setVerticesData(B.VertexBuffer.ColorKind,colors);shadow.hasVertexAlpha=true;const sm=new B.StandardMaterial('contact shadow',this.scene);sm.disableLighting=true;sm.diffuseColor=new B.Color3(1,1,1);sm.transparencyMode=B.Material.MATERIAL_ALPHABLEND;sm.backFaceCulling=false;shadow.material=sm;
  for(const color of COLORS){const g=new Geometry();elf(g,{x:0,y:0,z:0,a:0,color,item:'',moving:false},0,true);this.batch('far:'+color,g);}
  const powder=new Geometry();powder.smoothSphere(0,0,0,.12,.09,.12,'#f5faff',6,4);this.batch('powder',powder);
  this.workers=[[25,-27,Math.PI,'#3da66d'],[43,-23,0,'#d44e47'],[25,-19,Math.PI,'#4d91db'],[43,-31,0,'#f0af41']].map(([x,z,a,color],i)=>({x,z,y:0,a,color,hat:'elf',skin:SKINS[i],moving:false,emote:'wave',emoteAge:0,item:''}));
  this.demo=COLORS.map((color,i)=>({color,hat:HATS[i%HATS.length],skin:SKINS[i%SKINS.length],item:i%3===0?'gift':'',moving:true}));
  for(const item of ITEMS){const g=new Geometry();if(item.startsWith('ornament-'))ornament(g,0,.25,0,item.split('-')[1]);else if(item.includes('-'))cargo(g,0,0,0,item.split('-')[1],item.startsWith('gift-'));else if(item==='gift'||item==='toy')gift(g,0,0,0,.52,'#cb5157');else g.sphere(0,.25,0,.25,.25,.25,({ornament:'#e69b45',cookie:'#b77a43',dough:'#e4c08a',snow:'#fbfdff'})[item],7,4);this.batch('item:'+item,g);}
  for(const kind of ['snowstorm','giftlauncher','triple']){const g=new Geometry();toyMesh(g,0,0,0,kind);this.batch('toy:'+kind,g);}
  const snow=new Geometry();snow.sphere(0,0,0,.19,.19,.19,'#fffaff',7,4);this.batch('shot',snow);
  const present=new Geometry();gift(present,0,-.2,0,.42,'#d25556');this.batch('present',present);
  const gold=new Geometry();star(gold,0,0,0);this.batch('star',gold);const pad=new Geometry();bouncePad(pad,0,0);this.batch('bouncepad',pad);
  for(const c of ['red','blue','gold']){const g=new Geometry();ornament(g,0,.42,0,c);this.batch('loot:'+c,g);const d=new Geometry();d.sphere(0,0,0,.27,.27,.27,{red:'#e14d64',blue:'#49b8ee',gold:'#ffd45b'}[c],8,5);this.batch('ornament-progress:'+c,d);}for(const c of ['red','green','blue']){const g=new Geometry();cargo(g,0,0,0,c);this.batch('belt:'+c,g);}
  for(const [i,c] of ['#ffc84f','#d7485d','#45c8af'].entries()){const g=new Geometry();g.box(0,0,0,.10,.10,.15,c);this.batch('confetti:'+i,g);}
  const flake=new Geometry();flake.box(0,0,0,.055,.055,.055,'#f8fcff');this.batch('flake',flake);this.setWeather('twilight');
 }
 mesh(name,geometry){
  const B=this.B,m=new B.Mesh(name,this.scene),a=geometry.a,n=a.length/9;
  const positions=new Float32Array(n*3),normals=new Float32Array(n*3),colors=new Float32Array(n*4),indices=n>65535?new Uint32Array(n):new Uint16Array(n);
  for(let i=0;i<n;i++){const j=i*9,k=i*3,l=i*4;positions[k]=a[j];positions[k+1]=a[j+1];positions[k+2]=a[j+2];normals[k]=a[j+3];normals[k+1]=a[j+4];normals[k+2]=a[j+5];colors[l]=a[j+6];colors[l+1]=a[j+7];colors[l+2]=a[j+8];colors[l+3]=1;indices[i]=i;}
  const vd=new B.VertexData();Object.assign(vd,{positions,normals,colors,indices});vd.applyToMesh(m,false);m.material=this.material;m.useVertexColors=true;m.isPickable=false;return m;
 }
 upload(geometry){const m=this.mesh('village',geometry);m.freezeWorldMatrix();}
 batch(name,g){const mesh=this.mesh(name,g),limit=capacity(name),matrices=new Float32Array(limit*16);mesh.alwaysSelectAsActiveMesh=true;mesh.thinInstanceSetBuffer('matrix',matrices,16,false);mesh.thinInstanceCount=0;mesh.isVisible=false;this.groups.set(name,{mesh,matrices,count:0,limit});}
 add(key,x,y,z,a=0,scale=1){const g=this.groups.get(key);if(!g||g.count>=g.limit)return;const m=g.matrices,i=g.count++*16,c=Math.cos(a)*scale,s=Math.sin(a)*scale;m[i]=c;m[i+1]=0;m[i+2]=-s;m[i+3]=0;m[i+4]=0;m[i+5]=scale;m[i+6]=0;m[i+7]=0;m[i+8]=s;m[i+9]=0;m[i+10]=c;m[i+11]=0;m[i+12]=x;m[i+13]=y;m[i+14]=z;m[i+15]=1;}
 addMatrix(key,m){const g=this.groups.get(key);if(!g||g.count>=g.limit)return;g.matrices.set(m,g.count++*16);}
 actor(p,t){avatarParts(p,t,(key,m)=>this.addMatrix(key,m));if(p.knock>.2)for(let i=0;i<3;i++){const a=t*7+i*Math.PI*2/3;this.add('star',p.x-1.15*Math.sin(p.a)+.55*Math.cos(a),p.y+.42,p.z-1.15*Math.cos(p.a)+.55*Math.sin(a),a);}if(!p.knock&&ITEMS.includes(p.item))this.add('item:'+p.item,p.x+.48*Math.cos(p.a)+.52*Math.sin(p.a),p.y+.86,p.z-.48*Math.sin(p.a)+.52*Math.cos(p.a),p.a);if(p.toy&&!p.knock)this.add('toy:'+p.toy,p.x+.45*Math.cos(p.a)+.68*Math.sin(p.a),p.y+1.00,p.z-.45*Math.sin(p.a)+.68*Math.cos(p.a),p.a);}
 setQuality(q){this.quality=QUALITY[q]||QUALITY.medium;this.engine.setHardwareScalingLevel(this.quality.scale/Math.min(1.5,globalThis.devicePixelRatio||1));this.engine.resize();this.scene.fogEnd=q==='low'?90:135;if(this.glow)this.glow.isEnabled=q==='high';}
 setWeather(weather){if(this.weather===weather)return;this.weather=weather;const B=this.B;
  const palette={day:[[.57,.73,.85],[.67,.79,.88],1.02],twilight:[[.24,.39,.61],[.43,.57,.72],.82],night:[[.075,.13,.29],[.22,.31,.48],.7]}[weather]||[[.48,.65,.79],[.61,.74,.85],.9];
  this.scene.clearColor=new B.Color4(...palette[0],1);this.scene.fogColor=new B.Color3(...palette[1]);this.sky.intensity=palette[2];this.sun.intensity=weather==='night'?.13:weather==='day'?.44:.30;this.aurora.isVisible=weather!=='day';this.moon.isVisible=weather!=='day';this.lightDecor.material.emissiveColor.set(weather==='day'?.08:.22,weather==='day'?.05:.14,.07);}
 drawScene(actors,shots,stars,eye,at,t,menu,props=[],treeProgress=0,loot=[],belt=[],own=null,paused=false,decorations=[],toys=[],confetti=[],pads=[],events=[]){
  for(const g of this.groups.values())g.count=0;
  for(const p of actors){const distance=Math.hypot(p.x-eye[0],p.z-eye[2]);if(distance>85||(p===own&&distance<1.1))continue;if(p===own||distance<this.quality.lod||p.knock||p.seat||p.toy)this.actor(p,t);else this.add('far:'+p.color,p.x,p.y+(p.moving?Math.abs(Math.sin(t*9+p.x))*.06:0),p.z,p.a);if(p.moving&&p.y<.15&&distance<19&&Math.sin(t*10+p.x)>.25)this.add('powder',p.x-Math.sin(p.a)*.6,.19,p.z-Math.cos(p.a)*.6,t,1.2);}
  for(const e of burstParticles(events.filter(e=>Math.hypot(e.x-eye[0],e.z-eye[2])<40),this.quality.fx))this.add(e.key,e.x,e.y,e.z,e.angle,e.scale);
  for(const [eid,x,z,age] of confetti)for(let i=0;i<8;i++){const a=i*2.399+eid,r=.15+age*2.8;this.add('confetti:'+(i%3),x+Math.cos(a)*r,.45+Math.sin(age*Math.PI)*1.8,z+Math.sin(a)*r,t*8+i);}
  for(const [x,z] of pads)this.add('bouncepad',x,0,z);
  for(const [,x,z,kind] of toys)this.add('toy:'+kind,x,.8+Math.sin(t*3+x)*.1,z,t*.5);
  for(const [,x,z] of props)this.add('present',x,.2,z,0);
  for(let i=0;i<treeProgress;i++){const band=Math.floor(i/15),a=i*2.399,r=4.1-band*.75;this.add('ornament-progress:'+(decorations[i]||['red','gold','blue'][i%3]),Math.cos(a)*r,2.25+band*1.7,Math.sin(a)*r,t*.2);}
  for(const [,x,z,c] of loot)if(Math.hypot(x-eye[0],z-eye[2])<75)this.add('loot:'+c,x,Math.sin(t*2.5+x)*.1,z,t*.5);
  for(const [,lane,x,z,c] of belt)this.add('belt:'+c,x,1.15,z,0);
  for(const [b,m] of this.roofs)m.isVisible=!own||!inside(own.x,own.z,b,2.5);
  // Decorative local workers, no scores and no collision. The actual toys are server-controlled.
  for(const [i,p] of this.workers.entries())if(Math.hypot(p.x-eye[0],p.z-eye[2])<45){p.emote=paused?'':'wave';p.emoteAge=paused?0:(t+i*.7)%3;this.actor(p,t);}
  for(const s of shots)this.add(s[4]==='gift'?'present':'shot',s[1],s[3],s[2],t*6);
  for(const s of stars)this.add('star',s[1],Math.sin(t*3+s[1])*.13,s[2],t);
  if(menu)for(let i=0;i<8;i++){const a=i*Math.PI/4+t*.12;const p=this.demo[i];Object.assign(p,{x:Math.cos(a)*8,z:Math.sin(a)*8,y:0,a:-a});this.actor(p,t);}
  for(let i=0;i<this.quality.snow;i++)this.add('flake',eye[0]+Math.sin(i*53.14)*22,((i*3.13-t*(.5+i%3*.2))%18+18)%18,eye[2]+Math.cos(i*31.21)*22);
  for(const g of this.groups.values()){g.mesh.isVisible=g.count>0;g.mesh.thinInstanceCount=g.count;if(g.count){if(typeof g.mesh.thinInstancePartialBufferUpdate==='function')g.mesh.thinInstancePartialBufferUpdate('matrix',g.matrices.subarray(0,g.count*16),0);else g.mesh.thinInstanceBufferUpdated('matrix');}}
  if(this.w!==this.canvas.clientWidth||this.h!==this.canvas.clientHeight){this.w=this.canvas.clientWidth;this.h=this.canvas.clientHeight;this.engine.resize();}
  this.camera.position.set(...eye);this.camera.setTarget(new this.B.Vector3(...at));this.scene.render();this.matrix=this.scene.getTransformMatrix().m;return true;
 }
}
