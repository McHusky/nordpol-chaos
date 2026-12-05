import {winterDetails,burstParticles} from './visuals.js';
import {ROOMS,roomKind,roomDecor,FIREPLACES} from './rooms.js';
import {signBoards,signLabelQuads} from './village.js';
import {Mesh as Geometry,treeRadius,gift,star,ornament,worldRoofs,toyMesh,bouncePad,elf} from './engine.js';
import {WORLD,inside} from './world-layout.js';
import {avatarMeshes,avatarParts,COLORS,HATS,SKINS} from './avatar.js';
import {GLOW_COLORS,PANE_COLORS,splitByColors,glowOccluders,windowLight,vivid,palette,skyDome,skyColor,snowField,Footprints,breathPuffs,smokePuffs,chimneyTops,FallingGifts} from './atmosphere.js';
import {krampusMeshes,krampusParts,krampusRoamParts,KRAMPUS_SECONDS} from './krampus.js';
import {TEAMS,teamRing} from './teams.js';
import {santaMeshes,reindeerMeshes,sleighMeshes,firMeshes,santaParts,sleighTeamParts,santaFlight,flyingSantaParts,SEAT_BACK} from './santa.js';
import {partMatrix} from './avatar.js';
import {tossFlight} from './nordwiese.js';
import {snowmanMeshes,snowmanParts,rolledBallMatrix,fireworks,SPARK_COLORS,trophy,decoBundle} from './festive.js';
import {workshopItems,heldItemKey,toy,WorkerCrew,OVEN_PROPS,FACTORY} from './workshop.js';
import {plazaMeshes,plazaParts,plazaItems,BULB_COLORS} from './plaza.js';
import {parcoursMeshes,parcoursParts} from './parcours.js';
import {arenaMeshes,arenaParts} from './arena.js';
import {rodelMeshes,sledParts,hillHeight} from './rodel.js';
import {gaudiMeshes,cannonParts,passengerParts} from './gaudi.js';
import {snowfightMeshes,snowfightParts,GIANT_SCALE} from './snowfight.js';
import {bonusMeshes,bonusParts} from './bonus.js';
// rc.12: trophies after the award ceremony, the snowman decoration from Herr Frost.
const ITEMS=['gift','toy','ornament','cookie','dough','snow','deko','trophy1','trophy2','trophy3',...['red','blue','gold'].map(c=>'ornament-'+c)];
// rc.13: carried bakery and workshop items (dough, trays of cookies, toys, wrapped gifts).
const SHOP_ITEMS=new Map([...workshopItems(),...plazaItems()]),HELD=new Set([...ITEMS,...SHOP_ITEMS.keys()]);
const heldKey=item=>heldItemKey(item)||item;
// rc.11: Santa exists twice at most (standing or flying), detailed racing sleighs are capped
// at DETAILED_SLEIGHS (two reindeer each) plus the parked and the flying team of five.
const DETAILED_SLEIGHS=40;
// rc.12: up to 80 snowmen (three balls each) plus one rolled ball per elf; firework sparks per colour.
export const capacity=key=>key==='snow:ball'?360:key.startsWith('spark:')?200:key.startsWith('santa:')?4:key==='deer:leg'?4*(2*DETAILED_SLEIGHS+10):key.startsWith('deer:')?2*DETAILED_SLEIGHS+10:key==='sleigh:big'?2:key.startsWith('sleigh:')?110:key==='fir:tree'?256:key.startsWith('elf:')?256:key.startsWith('far:')?128:key==='shot'||key==='present'?512:key.startsWith('confetti:')?256:key==='flake'||key==='footprint'?440:key.startsWith('krampus:')?4:key==='halo'?64:key==='breath'?90:key.startsWith('team:')?128:160;
// Shadows: map size and the world-space square around the player they cover.
const QUALITY={low:{scale:1.65,snow:50,lod:19,fx:50,shadow:0,shadowSize:0,glow:false,prints:0,breath:0},medium:{scale:1.15,snow:170,lod:32,fx:100,shadow:1024,shadowSize:56,glow:true,prints:260,breath:45},high:{scale:1,snow:320,lod:42,fx:140,shadow:2048,shadowSize:74,glow:true,prints:440,breath:90}};
const C3=(B,c)=>{const n=parseInt(c.replace('#',''),16);return new B.Color3((n>>16&255)/255,(n>>8&255)/255,(n&255)/255);};
// rc.11: the fir on the shoulder (top pointing backwards), swung further back while charging.
export function firCarry(p){const c=Math.cos(p.a),s=Math.sin(p.a),dx=.42,dz=.05;return partMatrix(p.x+dx*c+dz*s,p.y+1.28,p.z-dx*s+dz*c,p.a,-1.2-.7*(p.charge||0),.1,.85);}
const PARKED=WORLD.props.filter(q=>q[6]==='sleigh').map(([x,z])=>[x,z]);
// Babylon owns the persistent GPU buffers. Geometry is generated once per model,
// never once per player per frame. Thin instances batch actors by color and pose.
export class BabylonRenderer {
 // rc.18: the saved quality comes in right away, so a start on 'low' or 'high' does not size the
 // canvas for 'medium' first and build (and drop) a medium shadow map on upload.
 constructor(canvas,quality='medium'){
  const B=this.B=globalThis.BABYLON;if(!B?.Engine)throw Error('Babylon.js asset missing');
  this.canvas=canvas;this.engine=new B.Engine(canvas,true,{preserveDrawingBuffer:false,stencil:false,powerPreference:'high-performance'},false);
  this.scene=new B.Scene(this.engine);this.scene.useRightHandedSystem=true;
  this.scene.clearColor=new B.Color4(.24,.39,.61,1);this.scene.fogMode=B.Scene.FOGMODE_LINEAR;this.scene.fogColor=new B.Color3(.61,.74,.85);this.scene.fogStart=45;this.scene.fogEnd=115;
  this.scene.skipPointerMovePicking=true;this.scene.autoClear=true;
  // The game handles mouse and keyboard itself. Babylon's scene input calls preventDefault on
  // pointerdown, which suppresses mousedown/mouseup and mousemove while a button is held, so
  // click-to-capture, click-to-throw and drag-to-turn never arrived (rc.8 fix).
  this.scene.preventDefaultOnPointerDown=this.scene.preventDefaultOnPointerUp=false;this.scene.detachControl();
  // rc.10 grading: neutral tone mapping keeps lit snow from clipping, a stronger contrast and
  // +22 saturation give the toy-like colours some punch; a dark-blue vignette frames the village.
  const ip=this.scene.imageProcessingConfiguration;ip.contrast=1.2;ip.toneMappingEnabled=true;ip.toneMappingType=B.ImageProcessingConfiguration.TONEMAPPING_KHR_PBR_NEUTRAL;ip.colorCurvesEnabled=true;const curves=new B.ColorCurves();curves.globalSaturation=22;ip.colorCurves=curves;ip.vignetteEnabled=true;ip.vignetteWeight=1.6;ip.vignetteStretch=.25;ip.vignetteColor=new B.Color4(.04,.06,.16,0);ip.vignetteBlendMode=B.ImageProcessingConfiguration.VIGNETTEMODE_MULTIPLY;
  this.camera=new B.FreeCamera('third-person',new B.Vector3(18,12,22),this.scene);this.camera.minZ=.12;this.camera.maxZ=220;this.camera.fov=Math.PI/3;this.scene.activeCamera=this.camera;
  const sky=this.sky=new B.HemisphericLight('winter sky',new B.Vector3(-.4,.85,.35),this.scene);sky.intensity=.9;sky.groundColor=new B.Color3(.42,.52,.65);
  this.material=new B.StandardMaterial('vertex colors',this.scene);this.material.diffuseColor=new B.Color3(1,1,1);this.material.specularColor=new B.Color3(.10,.10,.10);this.material.specularPower=48;this.material.backFaceCulling=false;
  const sun=this.sun=new B.DirectionalLight('winter sun',new B.Vector3(-.6,-1,.4),this.scene);sun.intensity=.35;sun.diffuse=new B.Color3(1,.88,.72);sun.position=new B.Vector3(30,60,-20);
  sun.autoUpdateExtends=false;sun.autoCalcShadowZBounds=false;sun.shadowMinZ=1;sun.shadowMaxZ=170;
  // Local indoor lighting is bounded to the appropriate building meshes by range.
  for(const x of [-34,34]){const light=new B.PointLight('workshop light '+x,new B.Vector3(x,4.6,-25),this.scene);light.diffuse=new B.Color3(1,.82,.59);light.intensity=.55;light.range=21;}
  // rc.18: a flickering fire in the Wichtelstube and warm pendant light in the café. The snow field
  // outside the walls stays out of their reach; materials take up to six lights (see below).
  this.fireLights=FIREPLACES.map(([x,,z])=>{const l=new B.PointLight('fireplace',new B.Vector3(x,.95,z+.55),this.scene);l.diffuse=new B.Color3(1,.56,.26);l.specular=new B.Color3(0,0,0);l.intensity=.9;l.range=7.5;return l;});
  for(const [key,x,z] of ROOMS)if(roomKind(key)==='cafe'){const l=new B.PointLight('cafe light',new B.Vector3(x,3.4,z-1.2),this.scene);l.diffuse=new B.Color3(1,.8,.55);l.specular=new B.Color3(0,0,0);l.intensity=.65;l.range=8;this.cafeLight=l;}
  this.material.maxSimultaneousLights=6;
  this.scene.ambientColor=new B.Color3(.12,.13,.17);
  // Sky: an unlit gradient dome that follows the camera and ignores fog.
  this.dome=this.mesh('sky-dome',skyDome());const dm=new B.StandardMaterial('sky gradient',this.scene);dm.disableLighting=true;dm.emissiveColor=new B.Color3(1,1,1);dm.fogEnabled=false;dm.backFaceCulling=false;dm.disableDepthWrite=true;this.dome.material=dm;this.dome.infiniteDistance=true;this.dome.isPickable=false;this.dome.applyFog=false;this.dome.alwaysSelectAsActiveMesh=true;
  this.domeColors=this.dome.getVerticesData(B.VertexBuffer.ColorKind);this.domePositions=this.dome.getVerticesData(B.VertexBuffer.PositionKind);
  // Snow cover: shaded white with faint blue hollows; drifts rise beyond the fence.
  this.snowfield=this.mesh('snowfield',snowField());this.snowfield.freezeWorldMatrix();this.snowfield.receiveShadows=true;
  for(const l of [...this.fireLights,this.cafeLight].filter(Boolean))l.excludedMeshes.push(this.snowfield);
  this.roofs=worldRoofs().map(([b,g])=>{const mesh=this.mesh('roof-'+b[0],g);mesh.freezeWorldMatrix();mesh.receiveShadows=true;return [b,mesh];});
  // The sky uses two small unlit translucent ribbons; the entire decoration is generated once.
  const aurora=new Geometry();for(let band=0;band<2;band++)for(let i=0;i<44;i++){
   const point=(j,top)=>{const a=j/44*Math.PI*1.4-Math.PI*.2,x=Math.cos(a)*99,z=Math.sin(a)*99,y=32+band*7+Math.sin(a*4+band)*7+(top?9+Math.sin(a*7)*4:0);return [x,y,z];};
   aurora.quad(point(i,false),point(i+1,false),point(i+1,true),point(i,true),band?'#89b9fa':'#4de0b0');}
  this.aurora=this.mesh('aurora',aurora);const am=new B.StandardMaterial('aurora glow',this.scene);am.disableLighting=true;am.emissiveColor=new B.Color3(.65,1,.85);am.alpha=.42;am.backFaceCulling=false;am.fogEnabled=false;am.disableDepthWrite=true;am.alphaMode=B.Constants.ALPHA_ADD;this.aurora.material=am;
  // rc.10: a curtain, not a hard-edged band: bright lower edge fading upwards and towards both ends.
  {const ac=this.aurora.getVerticesData(B.VertexBuffer.ColorKind);for(let v=0;v<ac.length/4;v++){const quad=Math.floor(v/6)%44,top=[0,0,1,0,1,1][v%6];ac[v*4+3]=(top?0:1)*Math.sin(Math.PI*(quad+.5)/44);}this.aurora.setVerticesData(B.VertexBuffer.ColorKind,ac);this.aurora.hasVertexAlpha=true;}this.aurora.isPickable=false;this.aurora.freezeWorldMatrix();
  this.groups=new Map();this.mode='Babylon.js';
  const details=winterDetails();this.details=[];for(const key of ['wood','snow']){const mesh=this.mesh('detail-'+key,details[key]);mesh.freezeWorldMatrix();mesh.receiveShadows=true;this.details.push(mesh);}
  const lm=new B.StandardMaterial('warm festive emission',this.scene);lm.disableLighting=true;lm.diffuseColor=new B.Color3(.85,.85,.85);lm.emissiveColor=new B.Color3(.16,.10,.05);lm.specularColor=B.Color3.Black();
  // rc.18: like the village bulbs, the festive lights carry the black occluders (walls, booths)
  // first, so in the glow pass a bulb behind a wall fails the depth test instead of blooming through.
  const festive=glowOccluders();festive.a=festive.a.concat(vivid(details.lights).a);
  this.lightDecor=this.mesh('festive-lights',festive);this.lightDecor.material=lm;this.lightDecor.freezeWorldMatrix();
  // rc.18 Wegweiser: the board labels share one canvas texture.
  this.signLabels=this.signLabelMesh();
  // rc.18: the walkable rooms: floors, panelling, beams, shelves and lamps; candles and bulbs glow.
  const rooms=roomDecor(Geometry);this.roomDecor=this.mesh('room-decor',rooms.decor);this.roomDecor.freezeWorldMatrix();this.roomDecor.receiveShadows=true;
  this.roomLights=this.mesh('room-lights',vivid(rooms.lights));this.roomLights.material=lm;this.roomLights.freezeWorldMatrix();
  const mm=new B.StandardMaterial('moon emission',this.scene);mm.disableLighting=true;mm.fogEnabled=false;mm.emissiveColor=new B.Color3(.35,.38,.48);this.moon=this.mesh('moon-stars',details.moon);this.moon.material=mm;this.moon.freezeWorldMatrix();
  // Unlit material for window panes and the village's own light bulbs.
  // Unlit Babylon materials output emissive x vertex color, so emissive is the brightness.
  this.glowMaterial=new B.StandardMaterial('window glow',this.scene);this.glowMaterial.disableLighting=true;this.glowMaterial.emissiveColor=new B.Color3(1,1,1);this.glowMaterial.specularColor=B.Color3.Black();this.glowMaterial.backFaceCulling=false;
  // Soft additive light halos around lamps and the tree star, visible at dusk and night.
  const halo=new Geometry();halo.quad([-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0],'#ffffff',[0,0,1]);
  const ht=new B.DynamicTexture('halo texture',{width:128,height:128},this.scene,false);const hc=ht.getContext(),grad=hc.createRadialGradient(64,64,0,64,64,64);
  grad.addColorStop(0,'rgba(255,226,160,1)');grad.addColorStop(.25,'rgba(255,196,120,.55)');grad.addColorStop(.6,'rgba(255,170,90,.14)');grad.addColorStop(1,'rgba(255,160,80,0)');hc.fillStyle=grad;hc.fillRect(0,0,128,128);ht.hasAlpha=true;ht.update();
  const hm=this.haloMaterial=new B.StandardMaterial('lamp halo',this.scene);hm.disableLighting=true;hm.emissiveTexture=ht;hm.opacityTexture=ht;hm.alphaMode=B.Constants.ALPHA_ADD;hm.disableDepthWrite=true;hm.fogEnabled=false;hm.backFaceCulling=false;
  this.halos=[...WORLD.lamps.map(([x,z])=>[x,3.3,z,1.55]),[0,11.8,0,2.6],[-34,5.25,-12.2,2.2],[34,5.25,-12.2,2.2]];
  // rc.10: warm pools of light on the snow below the lamps, around the tree and at the workshop doors.
  const pt=new B.DynamicTexture('light pool texture',{width:128,height:128},this.scene,false),pc=pt.getContext(),pg=pc.createRadialGradient(64,64,0,64,64,64);
  pg.addColorStop(0,'rgba(255,200,130,.9)');pg.addColorStop(.35,'rgba(255,176,98,.45)');pg.addColorStop(.7,'rgba(255,150,80,.12)');pg.addColorStop(1,'rgba(255,140,70,0)');pc.fillStyle=pg;pc.fillRect(0,0,128,128);pt.hasAlpha=true;pt.update();
  const pm=this.poolMaterial=new B.StandardMaterial('light pool',this.scene);pm.disableLighting=true;pm.emissiveTexture=pt;pm.opacityTexture=pt;pm.alphaMode=B.Constants.ALPHA_ADD;pm.disableDepthWrite=true;pm.fogEnabled=false;pm.backFaceCulling=false;
  this.pools=[...WORLD.lamps.map(([x,z])=>[x,z,3.6]),[0,0,9.5],[-34,-10.6,4.2],[34,-10.6,4.2]];
  this.setQuality(quality);
  for(const [key,g] of avatarMeshes())this.batch(key,g);
  for(const [key,g] of rodelMeshes())this.batch(key,g);
  for(const [key,g] of gaudiMeshes())this.batch(key,g);this.gaudi=null;
  for(const [key,g] of snowfightMeshes())this.batch(key,g);this.snowfight=null;
  for(const [key,g] of bonusMeshes())this.batch(key,g);this.bonus=null;this.storm=null;this.stormFog=0;
  const shadow=this.groups.get('elf:shadow').mesh,positions=shadow.getVerticesData(B.VertexBuffer.PositionKind),colors=shadow.getVerticesData(B.VertexBuffer.ColorKind);
  for(let i=0;i<positions.length/3;i++){const x=positions[i*3],z=positions[i*3+2],a=Math.max(0,1-Math.hypot(x/.57,z/.45));colors[i*4]=.13;colors[i*4+1]=.20;colors[i*4+2]=.29;colors[i*4+3]=a*.42;}
  shadow.setVerticesData(B.VertexBuffer.ColorKind,colors);shadow.hasVertexAlpha=true;const sm=this.contactShadow=new B.StandardMaterial('contact shadow',this.scene);sm.disableLighting=true;sm.diffuseColor=new B.Color3(1,1,1);sm.transparencyMode=B.Material.MATERIAL_ALPHABLEND;sm.backFaceCulling=false;shadow.material=sm;
  for(const color of COLORS){const g=new Geometry();elf(g,{x:0,y:0,z:0,a:0,color,item:'',moving:false},0,true);this.batch('far:'+color,g);}
  const powder=new Geometry();powder.smoothSphere(0,0,0,.12,.09,.12,'#f5faff',6,4);this.batch('powder',powder);
  this.crew=new WorkerCrew(SKINS.slice(0,4));
  this.demo=COLORS.map((color,i)=>({color,hat:HATS[i%HATS.length],skin:SKINS[i%SKINS.length],item:i%3===0?'gift':'',moving:true}));
  for(const item of ITEMS){const g=new Geometry();if(item.startsWith('trophy'))trophy(g,0,-.16,0,Number(item.at(-1)),1.1);else if(item==='deko')decoBundle(g,0,0,0);else if(item.startsWith('ornament-'))ornament(g,0,.25,0,item.split('-')[1]);else if(item==='gift'||item==='toy')gift(g,0,0,0,.52,'#cb5157');else g.sphere(0,.25,0,.25,.25,.25,({ornament:'#e69b45',cookie:'#b77a43',dough:'#e4c08a',snow:'#fbfdff'})[item],7,4);this.batch('item:'+item,g);}
  for(const [key,build] of SHOP_ITEMS){const g=new Geometry();build(g);this.batch('item:'+key,g);}
  const fire=new Geometry();fire.box(0,0,0,1,1,.06,'#ffffff');this.batch('shop:fire',fire);const smoke=new Geometry();smoke.smoothSphere(0,0,0,.3,.26,.3,'#b9b4b0',8,5);this.batch('shop:smoke',smoke);
  for(const kind of ['snowstorm','giftlauncher','triple']){const g=new Geometry();toyMesh(g,0,0,0,kind);this.batch('toy:'+kind,g);}
  const snow=new Geometry();snow.sphere(0,0,0,.19,.19,.19,'#fffaff',7,4);this.batch('shot',snow);
  const present=new Geometry();gift(present,0,-.2,0,.42,'#d25556');this.batch('present',present);
  const gold=new Geometry();star(gold,0,0,0);this.batch('star',gold);const pad=new Geometry();bouncePad(pad,0,0);this.batch('bouncepad',pad);
  for(const c of ['red','blue','gold']){const g=new Geometry();ornament(g,0,.42,0,c);this.batch('loot:'+c,g);const d=new Geometry();d.sphere(0,0,0,.27,.27,.27,{red:'#e14d64',blue:'#49b8ee',gold:'#ffd45b'}[c],8,5);this.batch('ornament-progress:'+c,d);}for(const k of FACTORY.kinds){const g=new Geometry();toy(g,0,0,0,k);this.batch('belt:'+k,g);}
  for(const [i,c] of ['#ffc84f','#d7485d','#45c8af'].entries()){const g=new Geometry();g.box(0,0,0,.10,.10,.15,c);this.batch('confetti:'+i,g);}
  // rc.10: round flakes; the old 5.5 cm cubes read as dice lying in the snow.
  const flake=new Geometry();flake.smoothSphere(0,0,0,.034,.034,.034,'#f8fcff',6,4);this.batch('flake',flake);
  // Boot prints: a sole and a heel pressed slightly darker into the snow.
  const print=new Geometry();print.disk(0,0,.05,.085,.11,'#b8cadc',10);print.disk(0,0,-.12,.07,.07,'#b8cadc',8);this.batch('footprint',print);this.footprints=new Footprints();this.falling=new FallingGifts();
  this.batch('halo',halo);this.groups.get('halo').mesh.material=hm;this.planarUV(this.groups.get('halo').mesh,0,1);
  const pool=new Geometry();pool.quad([-1,0,-1],[-1,0,1],[1,0,1],[1,0,-1],'#ffffff',[0,1,0]);this.batch('pool',pool);this.groups.get('pool').mesh.material=pm;this.planarUV(this.groups.get('pool').mesh,0,2);
  // Breath clouds: soft, slightly see-through white puffs (rc.8).
  const breath=new Geometry();breath.smoothSphere(0,0,0,.16,.13,.16,'#ffffff',8,5);this.batch('breath',breath);
  // rc.18: fireplace flames (orange outside, a yellow core in front), unlit and blooming.
  const flame=new Geometry();flame.cyl(0,.27,0,.19,0,.54,'#ff8f3a',6);this.batch('flame',flame);
  const core=new Geometry();core.cyl(0,.17,0,.1,0,.34,'#ffe38a',6);this.batch('flame:core',core);
  const fm=new B.StandardMaterial('fire',this.scene);fm.disableLighting=true;fm.emissiveColor=new B.Color3(1,1,1);fm.specularColor=B.Color3.Black();fm.backFaceCulling=false;
  for(const k of ['flame','flame:core'])this.groups.get(k).mesh.material=fm;
  // rc.18: soft grey chimney smoke, a little brighter than the night sky behind it.
  const puff=new Geometry();puff.smoothSphere(0,0,0,.5,.42,.5,'#ffffff',8,5);this.batch('smoke',puff);this.chimneys=chimneyTops();
  const cm=new B.StandardMaterial('chimney smoke',this.scene);cm.diffuseColor=new B.Color3(.72,.74,.8);cm.emissiveColor=new B.Color3(.24,.26,.32);cm.specularColor=new B.Color3(0,0,0);cm.alpha=.3;cm.disableDepthWrite=true;this.groups.get('smoke').mesh.material=cm;
  const bm=new B.StandardMaterial('breath',this.scene);bm.diffuseColor=new B.Color3(.84,.89,.97);bm.emissiveColor=new B.Color3(.32,.36,.43);bm.specularColor=new B.Color3(0,0,0);bm.alpha=.55;bm.disableDepthWrite=true;this.groups.get('breath').mesh.material=bm;
  // rc.9: team rings under the elves' feet, lit by their own colour so they read at night.
  for(const [key,team] of Object.entries(TEAMS)){const g=new Geometry();teamRing(g,team.color);this.batch('team:'+key,g);const c=B.Color3.FromHexString(team.color),m=new B.StandardMaterial('team '+key,this.scene);m.diffuseColor=c;m.emissiveColor=c.scale(.85);m.specularColor=new B.Color3(0,0,0);this.groups.get('team:'+key).mesh.material=m;}
  this.roaming=null;
  for(const [key,g] of krampusMeshes())this.batch(key,g);
  const km=new B.StandardMaterial('krampus eyes',this.scene);km.disableLighting=true;km.emissiveColor=new B.Color3(1,.9,.7);this.groups.get('krampus:eyes').mesh.material=km;
  const ks=this.groups.get('krampus:shadow').mesh;ks.material=sm;ks.hasVertexAlpha=true;const kc=ks.getVerticesData(B.VertexBuffer.ColorKind);for(let i=3;i<kc.length;i+=4)kc[i]=.38;ks.setVerticesData(B.VertexBuffer.ColorKind,kc);
  this.krampus=null;
  // rc.11: Santa, reindeer, racing sleighs and the throwing fir (thin instances like the elves).
  for(const parts of [santaMeshes(),reindeerMeshes(),sleighMeshes(),firMeshes()])for(const [key,g] of parts)this.batch(key,g);
  for(const key of ['santa:shadow','sleigh:shadow']){const m=this.groups.get(key).mesh;m.material=sm;m.hasVertexAlpha=true;const c=m.getVerticesData(B.VertexBuffer.ColorKind);for(let i=3;i<c.length;i+=4)c[i]=.36;m.setVerticesData(B.VertexBuffer.ColorKind,c);}
  const rm=new B.StandardMaterial('rudolph nose',this.scene);rm.disableLighting=true;rm.emissiveColor=new B.Color3(1,.25,.3);this.groups.get('deer:rudolph').mesh.material=rm;
  this.nordwiese=null;
  // rc.12: snowman parts and firework sparks (unlit, in their own colour, so they bloom in it).
  for(const [key,g] of snowmanMeshes())this.batch(key,g);
  for(const [key,g] of plazaMeshes())this.batch(key,g);this.plaza=null;
  for(const [key,g] of parcoursMeshes())this.batch(key,g);this.parcours=null;
  for(const [key,g] of arenaMeshes())this.batch(key,g);this.arena=null;
  this.festive=null;
  SPARK_COLORS.forEach((c,i)=>{const g=new Geometry();g.smoothSphere(0,0,0,.3,.3,.3,'#ffffff',6,4);this.batch('spark:'+i,g);const m=new B.StandardMaterial('spark '+i,this.scene);m.disableLighting=true;m.emissiveColor=B.Color3.FromHexString(c);m.diffuseColor=B.Color3.Black();m.specularColor=B.Color3.Black();m.fogEnabled=false;this.groups.get('spark:'+i).mesh.material=m;});
  {const m=new B.StandardMaterial('oven fire',this.scene);m.disableLighting=true;m.emissiveColor=B.Color3.FromHexString('#ff6a1a');m.diffuseColor=B.Color3.Black();m.specularColor=B.Color3.Black();this.groups.get('shop:fire').mesh.material=m;}
  // rc.14: tree garlands, the halo and the top star shine in their own (vertex) colours.
  // rc.15: comets and the sparks of comet tails and treasure light beams shine the same way.
  const shiny=[...BULB_COLORS.map((c,i)=>this.groups.get('plaza:bulb:'+i).mesh),this.groups.get('plaza:topstar').mesh,this.groups.get('parc:comet').mesh,this.groups.get('parc:spark').mesh,this.groups.get('arena:star').mesh,this.groups.get('parc:beam').mesh];
  {const m=new B.StandardMaterial('plaza lights',this.scene);m.disableLighting=true;m.emissiveColor=B.Color3.White();m.diffuseColor=B.Color3.Black();m.specularColor=B.Color3.Black();for(const mesh of shiny)mesh.material=m;}
  // Optional selective bloom (medium/high): festive lights, windows, sky lights, Krampus eyes.
  try{if(B.GlowLayer){this.glow=new B.GlowLayer('festive glow',this.scene,{mainTextureRatio:.5,blurKernelSize:16});this.glow.intensity=.45;for(const m of [this.lightDecor,this.moon,this.aurora,this.groups.get('krampus:eyes').mesh,this.groups.get('deer:rudolph').mesh,...SPARK_COLORS.map((c,i)=>this.groups.get('spark:'+i).mesh),this.groups.get('shop:fire').mesh,...shiny])this.glow.addIncludedOnlyMesh(m);
   // The glow pass only knows the emissive colour, so every bulb bloomed white. Rendering the
   // bulbs with their own vertex-coloured material makes red bulbs glow red (rc.10).
   this.glow.referenceMeshToUseItsOwnMaterial(this.lightDecor);for(const m of shiny)this.glow.referenceMeshToUseItsOwnMaterial(m);}}catch(e){console.warn('Glow unavailable',e.message);}
  this.setQuality(this.qualityName||'medium');this.setWeather('twilight');
 }
 // rc.18: label quads of all signpost boards (village.js signLabelQuads) with one canvas texture,
 // two 512 x 100 slots per row. The text is drawn again once the Fredoka web font has loaded.
 signLabelMesh(){
  const B=this.B,boards=signBoards(WORLD.signs);if(!boards.length)return null;
  const SW=512,SH=100,cols=2,size=1024,tex=new B.DynamicTexture('sign labels',{width:size,height:size},this.scene,true);
  const draw=()=>{const c=tex.getContext();c.clearRect(0,0,size,size);
   boards.forEach((b,i)=>{const x=(i%cols)*SW,y=Math.floor(i/cols)*SH;c.fillStyle='#7a4f33';c.fillRect(x,y,SW,SH);c.fillStyle='#efdcb4';c.fillRect(x+7,y+9,SW-14,SH-18);
    let px=64;do{c.font=`600 ${px}px Fredoka, Nunito, system-ui, sans-serif`;px-=2;}while(c.measureText(b.label).width>SW-48&&px>20);
    c.fillStyle='#4a2a1a';c.textAlign='center';c.textBaseline='middle';c.fillText(b.label,x+SW/2,y+SH/2+3);});
   tex.update(true);};
  draw();if(document.fonts?.load)document.fonts.load('600 64px Fredoka').then(draw,()=>{});
  const positions=[],normals=[],uvs=[],indices=[];
  signLabelQuads(boards).forEach((q,k)=>{const col=q.slot%cols,row=Math.floor(q.slot/cols),u0=col*SW/size,u1=(col+1)*SW/size,v1=1-row*SH/size,v0=1-(row+1)*SH/size;
   for(const p of q.corners){positions.push(...p);normals.push(...q.n);}uvs.push(u0,v0,u1,v0,u1,v1,u0,v1);const o=k*4;indices.push(o,o+1,o+2,o,o+2,o+3);});
  const m=new B.Mesh('sign-labels',this.scene),vd=new B.VertexData();Object.assign(vd,{positions,normals,uvs,indices});vd.applyToMesh(m,false);
  const mat=new B.StandardMaterial('sign labels',this.scene);mat.diffuseTexture=tex;mat.specularColor=B.Color3.Black();mat.emissiveColor=new B.Color3(.32,.3,.27);mat.backFaceCulling=false;
  m.material=mat;m.isPickable=false;m.receiveShadows=true;m.freezeWorldMatrix();return m;
 }
 mesh(name,geometry){
  const B=this.B,m=new B.Mesh(name,this.scene),a=geometry.a,n=a.length/9;
  const positions=new Float32Array(n*3),normals=new Float32Array(n*3),colors=new Float32Array(n*4),indices=n>65535?new Uint32Array(n):new Uint16Array(n);
  for(let i=0;i<n;i++){const j=i*9,k=i*3,l=i*4;positions[k]=a[j];positions[k+1]=a[j+1];positions[k+2]=a[j+2];normals[k]=a[j+3];normals[k+1]=a[j+4];normals[k+2]=a[j+5];colors[l]=a[j+6];colors[l+1]=a[j+7];colors[l+2]=a[j+8];colors[l+3]=1;indices[i]=i;}
  const vd=new B.VertexData();Object.assign(vd,{positions,normals,colors,indices});vd.applyToMesh(m,false);m.material=this.material;m.useVertexColors=true;m.isPickable=false;return m;
 }
 // The village is split once: shaded geometry casts/receives shadows, light bulbs
 // and window panes become unlit, glowing geometry. Both stay pixel-aligned.
 upload(geometry){
  const {rest,glow}=splitByColors(geometry,GLOW_COLORS);
  const m=this.village=this.mesh('village',rest);m.freezeWorldMatrix();m.receiveShadows=true;
  // rc.18: the bulbs keep their bloom. Black boxes inside the houses come first in the same mesh,
  // so in the glow pass every light behind a wall fails the depth test instead of blooming through.
  const {rest:bulbs,glow:panes}=splitByColors(glow,PANE_COLORS);
  const occluded=glowOccluders();occluded.a=occluded.a.concat(vivid(bulbs,1.7).a);
  const g=this.villageGlow=this.mesh('village-glow',occluded);g.material=this.glowMaterial;g.freezeWorldMatrix();
  if(this.glow){this.glow.addIncludedOnlyMesh(g);this.glow.referenceMeshToUseItsOwnMaterial(g);}
  // The window panes stay crisp (no bloom, so muntins, curtains and candles read); their light
  // falls softly on the wall around the frame and on the snow in front (additive, night only).
  const wp=this.villageWindows=this.mesh('village-windows',panes);wp.material=this.glowMaterial;wp.freezeWorldMatrix();
  const B=this.B,light=windowLight(),wm=this.windowLightMaterial=new B.StandardMaterial('window light',this.scene);
  wm.disableLighting=true;wm.emissiveColor=new B.Color3(1,1,1);wm.specularColor=B.Color3.Black();wm.alphaMode=B.Constants.ALPHA_ADD;
  wm.transparencyMode=B.Material.MATERIAL_ALPHABLEND;wm.disableDepthWrite=true;wm.fogEnabled=false;wm.backFaceCulling=false;
  this.windowLights=[this.mesh('window-light-wall',light.wall),this.mesh('window-light-snow',light.ground)];
  for(const mesh of this.windowLights){mesh.material=wm;mesh.freezeWorldMatrix();}
  this.windowLightLevel(palette(this.weather));
  this.setQuality(this.qualityName||'medium');
 }
 // Texture coordinates from two local position axes in [-1,1] (halo and light-pool quads).
 planarUV(mesh,u,v){const p=mesh.getVerticesData(this.B.VertexBuffer.PositionKind),uv=new Float32Array(p.length/3*2);for(let i=0;i<p.length/3;i++){uv[i*2]=(p[i*3+u]+1)/2;uv[i*2+1]=(p[i*3+v]+1)/2;}mesh.setVerticesData(this.B.VertexBuffer.UVKind,uv);}
 batch(name,g){const mesh=this.mesh(name,g),limit=capacity(name),matrices=new Float32Array(limit*16);mesh.alwaysSelectAsActiveMesh=true;mesh.thinInstanceSetBuffer('matrix',matrices,16,false);mesh.thinInstanceCount=0;mesh.isVisible=false;this.groups.set(name,{mesh,matrices,count:0,limit});}
 add(key,x,y,z,a=0,scale=1){const g=this.groups.get(key);if(!g||g.count>=g.limit)return;const m=g.matrices,i=g.count++*16,c=Math.cos(a)*scale,s=Math.sin(a)*scale;m[i]=c;m[i+1]=0;m[i+2]=-s;m[i+3]=0;m[i+4]=0;m[i+5]=scale;m[i+6]=0;m[i+7]=0;m[i+8]=s;m[i+9]=0;m[i+10]=c;m[i+11]=0;m[i+12]=x;m[i+13]=y;m[i+14]=z;m[i+15]=1;}
 addMatrix(key,m){const g=this.groups.get(key);if(!g||g.count>=g.limit)return;g.matrices.set(m,g.count++*16);}
 // rc.17: p.ground is the hill height under the elf (rodel.js); positions stay ground-relative.
 actor(p,t){const y=p.y+(p.ground||0);avatarParts(p,t,(key,m)=>this.addMatrix(key,m));if(p.knock>.2)for(let i=0;i<3;i++){const a=t*7+i*Math.PI*2/3;this.add('star',p.x-1.15*Math.sin(p.a)+.55*Math.cos(a),y+.42,p.z-1.15*Math.cos(p.a)+.55*Math.sin(a),a);}if(!p.knock&&HELD.has(heldKey(p.item)))this.add('item:'+heldKey(p.item),p.x+.48*Math.cos(p.a)+.52*Math.sin(p.a),y+.86,p.z-.48*Math.sin(p.a)+.52*Math.cos(p.a),p.a);if(p.item==='fir'&&!p.knock)this.addMatrix('fir:tree',firCarry({...p,y}));if(p.toy&&!p.knock)this.add('toy:'+p.toy,p.x+.45*Math.cos(p.a)+.68*Math.sin(p.a),y+1.00,p.z-.45*Math.sin(p.a)+.68*Math.cos(p.a),p.a);}
 setQuality(q){
  this.qualityName=QUALITY[q]?q:'medium';this.quality=QUALITY[this.qualityName];const B=this.B;
  this.engine.setHardwareScalingLevel(this.quality.scale/Math.min(1.5,globalThis.devicePixelRatio||1));this.engine.resize();
  if(this.glow)this.glow.isEnabled=this.quality.glow;
  // Real-time sun/moon shadows on medium and high; low keeps the soft contact disks only.
  const size=this.quality.shadow;
  if(this.shadows&&this.shadows.getShadowMap().getSize().width!==size){this.shadows.dispose();this.shadows=null;}
  if(size&&!this.shadows&&this.village){
   const sg=this.shadows=new B.ShadowGenerator(size,this.sun);sg.usePercentageCloserFiltering=true;sg.filteringQuality=B.ShadowGenerator.QUALITY_MEDIUM;sg.bias=.0025;sg.normalBias=.03;sg.forceBackFacesOnly=true;sg.transparencyShadow=false;
   for(const m of [this.village,...this.roofs.map(r=>r[1]),...this.details])sg.addShadowCaster(m,false);
   for(const [key,g] of this.groups)if(key.startsWith('elf:')&&key!=='elf:shadow'||key.startsWith('far:')||key.startsWith('item:')||key.startsWith('toy:')||key.startsWith('krampus:')&&key!=='krampus:shadow'&&key!=='krampus:eyes'||/^(santa|deer|sleigh|fir|snow|rodel):/.test(key)&&!key.endsWith(':shadow')&&key!=='deer:rudolph'||['present','star','belt:red','belt:green','belt:blue','loot:red','loot:blue','loot:gold'].includes(key)){sg.addShadowCaster(g.mesh,false);g.mesh.receiveShadows=this.qualityName==='high';}
  }
  if(this.shadows)this.shadows.setDarkness(palette(this.weather).shadow);
  if(this.contactShadow)this.contactShadow.alpha=size?.55:1;
  this.applyFog();
 }
 applyFog(){const p=palette(this.weather),low=this.qualityName==='low',k=this.stormFog||0;this.scene.fogStart=p.fogStart*(low?.8:1)*(1-.75*k);this.scene.fogEnd=p.fogEnd*(low?.72:1)*(1-.55*k);}
 setWeather(weather){if(this.weather===weather&&this.domeReady)return;this.weather=weather;this.domeReady=true;const B=this.B,p=palette(weather);
  const fog=C3(B,p.fog);this.scene.clearColor=new B.Color4(fog.r,fog.g,fog.b,1);this.scene.fogColor=fog;this.applyFog();
  this.sky.intensity=p.hemi;this.sky.groundColor=C3(B,p.ground);this.sky.diffuse=C3(B,p.hemiColor);
  const d=new B.Vector3(...p.sun).normalize();this.sun.direction=d;this.sun.diffuse=C3(B,p.sunColor);this.sun.intensity=p.sunPower;this.sun.specular=C3(B,p.sunColor).scale(.3);
  this.scene.imageProcessingConfiguration.exposure=p.exposure;
  // Recolor the sky dome per vertex: horizon glow is warmer towards the sun.
  const pos=this.domePositions,col=this.domeColors,sx=-d.x,sz=-d.z,sl=Math.hypot(sx,sz)||1;
  for(let i=0;i<pos.length/3;i++){const x=pos[i*3],y=pos[i*3+1],z=pos[i*3+2],r=Math.hypot(x,y,z)||1;let c=skyColor(weather,y);
   if(weather!=='night'){const toward=Math.max(0,(x*sx+z*sz)/(Math.hypot(x,z)||1)/sl),band=Math.max(0,1-Math.abs(y/r-.04)*5);const w=Math.pow(toward,3)*band*(weather==='twilight'?.55:.18);c=c.map((v,k)=>v+([1,.72,.48][k]-v)*w);}
   col[i*4]=c[0];col[i*4+1]=c[1];col[i*4+2]=c[2];col[i*4+3]=1;}
  this.dome.setVerticesData(B.VertexBuffer.ColorKind,col);
  this.aurora.isVisible=p.aurora>0;this.aurora.material.alpha=.42*p.aurora;this.moon.isVisible=p.stars>0;this.moon.material.emissiveColor.set(.35+.6*p.stars,.36+.6*p.stars,.42+.58*p.stars);
  this.lightDecor.material.emissiveColor.set(.62+.38*p.glow,.6+.4*p.glow,.58+.42*p.glow);
  this.glowMaterial.emissiveColor.set(.72+.28*p.glow,.68+.32*p.glow,.6+.4*p.glow);
  if(this.glow)this.glow.intensity=.35+.5*p.glow;this.haloMaterial.alpha=.7*p.halo;this.poolMaterial.alpha=.8*p.halo;
  this.windowLightLevel(p);
  if(this.shadows)this.shadows.setDarkness(p.shadow);
 }
 // rc.18: window light follows the lamp halos: full at night, faint at dusk, off by day.
 windowLightLevel(p){if(!this.windowLightMaterial)return;this.windowLightMaterial.alpha=Math.min(1,.95*p.halo);for(const m of this.windowLights)m.isVisible=p.halo>.02;}
 // Private jump-scare: the Krampus appears for this client only.
 scare(k){this.krampus=k?{...k,start:null}:null;}
 // rc.9: the roaming Krampus from the server snapshot (null = none or switched off).
 roam(k){this.roaming=k||null;}
 drawScene(actors,shots,stars,eye,at,t,menu,props=[],treeProgress=0,loot=[],belt=[],own=null,paused=false,decorations=[],toys=[],confetti=[],pads=[],events=[]){
  for(const g of this.groups.values())g.count=0;
  const list=[...actors];
  const nw=this.nordwiese,add=(key,m)=>this.addMatrix(key,m);let detailed=0;
  // Racing sleighs: the nearest DETAILED_SLEIGHS get reindeer and a seated elf, the rest one far mesh.
  if(nw?.sleigh){const racers=list.filter(p=>p.sleigh).map(p=>[p,Math.hypot(p.x-eye[0],p.z-eye[2])]).sort((a,b)=>a[1]-b[1]);
   for(const [p,distance] of racers){if(distance>110)continue;const h=p.heading??p.a,c=Math.cos(h),s=Math.sin(h),sx=p.x-s*SEAT_BACK,sz=p.z-c*SEAT_BACK;
    if(detailed<DETAILED_SLEIGHS&&distance<this.quality.lod*1.6){detailed++;sleighTeamParts(p.x,0,p.z,h,t,p.speed||0,add,{phase:p.x*.3});if(!(p===own&&distance<1.1))avatarParts({...p,x:sx,z:sz,y:0,a:h,seat:'sleigh',item:'',toy:'',emote:'',knock:0,punch:0,moving:false,animation:null},t,add);}
    else{this.add('sleigh:far',p.x,0,p.z,h);this.add('far:'+p.color,sx,.38,sz,h);}
    if(p.boostLeft>0)for(let i=0;i<4;i++){const k=(t*3+i/4)%1;this.add('star',p.x-s*(1.6+k*2.5)+Math.sin(t*9+i)*.3,.3+k*.6,p.z-c*(1.6+k*2.5)+Math.cos(t*7+i)*.3,t*4+i,.55*(1-k));}}}
  for(const p of list){const distance=Math.hypot(p.x-eye[0],p.z-eye[2]);if(p.sleigh&&nw?.sleigh)continue;if(distance>85||(p===own&&distance<1.1))continue;const g=p.ground||0;
   // rc.18 Doppelsitzer: the passenger sits behind the driver on the same sled.
   if(p.riding){passengerParts(p,p.riding,t,add);continue;}
   // rc.17: a free sled with its rider; snow sprays behind fast sleds.
   if(p.sledding){sledParts(p,t,add);if((p.speed||0)>4&&distance<30)for(let i=0;i<2;i++){const k=(t*4+i/2+p.x)%1,h=p.heading??p.a;this.add('powder',p.x-Math.sin(h)*(.7+k*1.4)+Math.sin(t*13+i)*.2,g+.15+k*.35,p.z-Math.cos(h)*(.7+k*1.4),t,1.4*(1-k));}continue;}
   if(p.team&&Object.hasOwn(TEAMS,p.team)&&!p.seat)this.add('team:'+p.team,p.x,p.y+g,p.z,0);if(p===own||distance<this.quality.lod||p.knock||p.seat||p.toy)this.actor(p,t);else this.add('far:'+p.color,p.x,p.y+g+(p.moving?Math.abs(Math.sin(t*9+p.x))*.06:0),p.z,p.a);if(p.moving&&p.y<.15&&distance<19&&Math.sin(t*10+p.x)>.25)this.add('powder',p.x-Math.sin(p.a)*.6,.19+g,p.z-Math.cos(p.a)*.6,t,1.2);}
  if(this.quality.prints){this.footprints.limit=this.quality.prints;this.footprints.update(list,t,eye,this.iceActive);this.footprints.each(t,(x,z,a,s)=>this.add('footprint',x,.07,z,a,s));}
  if(this.quality.breath)for(const b of breathPuffs(list,t,eye,this.quality.breath))this.add('breath',b.x,b.y,b.z,0,b.scale);
  if(this.quality.breath)for(const b of smokePuffs(t,eye,this.chimneys))this.add('smoke',b.x,b.y,b.z,b.x,b.scale);
  for(const [i,[fx,fy,fz]] of FIREPLACES.entries()){if(Math.hypot(fx-eye[0],fz-eye[2])>45)continue;
   for(let k=0;k<3;k++){const f=Math.sin(t*11+k*2.1+i)*.5+Math.sin(t*17.3+k*1.3)*.3;this.add('flame',fx+(k-1)*.2,fy-.05,fz+Math.sin(k*2.6)*.06,t*1.7+k,.75+.18*f-(k===1?0:.12));}
   for(let k=0;k<2;k++)this.add('flame:core',fx+(k-.5)*.22,fy-.05,fz+.12,t*2+k,.85+.2*Math.sin(t*13+k*3));
   const l=this.fireLights[i];if(l)l.intensity=.82+.12*Math.sin(t*9.1+i)+.08*Math.sin(t*23.7);}
  for(const e of burstParticles(events.filter(e=>Math.hypot(e.x-eye[0],e.z-eye[2])<40),this.quality.fx))this.add(e.key,e.x,e.y,e.z,e.angle,e.scale);
  for(const [eid,x,z,age] of confetti)for(let i=0;i<8;i++){const a=i*2.399+eid,r=.15+age*2.8;this.add('confetti:'+(i%3),x+Math.cos(a)*r,.45+Math.sin(age*Math.PI)*1.8,z+Math.sin(a)*r,t*8+i);}
  for(const [x,z] of pads)this.add('bouncepad',x,0,z);
  for(const [,x,z,kind] of toys)this.add('toy:'+kind,x,.8+Math.sin(t*3+x)*.1,z,t*.5);
  this.falling.update(props,t);for(const [seq,x,z] of props){const [dy,spin]=this.falling.offset(seq,t);this.add('present',x,.2+dy+hillHeight(x,z),z,spin);}
  for(let i=0;i<treeProgress;i++){const band=Math.floor(i/15),a=i*2.399,y=2.25+band*1.7,r=treeRadius(y)+.3;this.add('ornament-progress:'+(decorations[i]||['red','gold','blue'][i%3]),Math.cos(a)*r,y,Math.sin(a)*r,t*.2);}
  for(const [,x,z,c] of loot)if(Math.hypot(x-eye[0],z-eye[2])<75)this.add('loot:'+c,x,Math.sin(t*2.5+x)*.1,z,t*.5);
  // rc.13: broken toys lie crooked, smoke a little and spark now and then.
  for(const [id,lane,x,z,kind,broken] of belt){if(!broken){this.add('belt:'+kind,x,1.15,z,0);continue;}const wob=Math.sin(t*9+id)*.12;this.add('belt:'+kind,x,1.15,z,.5+wob);for(let j=0;j<2;j++){const k=(t*.7+id*.37+j/2)%1;this.add('shop:smoke',x+.1+k*.2,1.95+k*1.1,z,0,.55+k*.9);}if(Math.sin(t*13+id*2.1)>.55)this.add('spark:0',x+.2,1.8,z+.15,t*20,.45);}
  for(const [b,m] of this.roofs)m.isVisible=!own||!inside(own.x,own.z,b,2.5);
  // Decorative factory crew (rc.13): loaders put toys on the belts, catchers take what runs off.
  // No scores and no collision; the toys themselves are server-controlled.
  for(const p of this.crew.update(belt,t))if(Math.hypot(p.x-eye[0],p.z-eye[2])<45)this.actor(p,t);
  // rc.13 ovens: the window glows with the trays inside, burnt trays smoke from the chimney.
  const ws=this.workshop;if(ws?.load)for(const [i,[x,z,w,d,h]] of OVEN_PROPS.entries()){const [n,burnt]=ws.load[i]||[0,0];if(Math.hypot(x-eye[0],z-eye[2])>60)continue;
   if(n)this.addMatrix('shop:fire',[w*.36,0,0,0,0,h*.18*(.75+.25*Math.min(1,n/4))*(1+.06*Math.sin(t*9+i)),0,0,0,0,1,0,x,h*.55,z+d/2+.2,1]);
   for(let j=0;j<Math.min(3,burnt);j++){const k=(t*.45+j/3)%1;this.add('shop:smoke',x+.9+Math.sin(t+j)*.15,2.5+k*2.4,z-.5,0,.6+k*1.2);}}
  for(const s of shots)this.add(s[4]==='gift'?'present':'shot',s[1],s[3]+hillHeight(s[1],s[2]),s[2],t*6,s[4]==='giant'?GIANT_SCALE:1);
  for(const s of stars)this.add('star',s[1],Math.sin(t*3+s[1])*.13,s[2],t);
  if(menu)for(let i=0;i<8;i++){const a=i*Math.PI/4+t*.12;const p=this.demo[i];Object.assign(p,{x:Math.cos(a)*8,z:Math.sin(a)*8,y:0,a:-a});this.actor(p,t);}
  if(this.roaming)krampusRoamParts(this.roaming,t,(key,m)=>this.addMatrix(key,m));
  if(this.krampus){const k=this.krampus;if(k.start===null)k.start=t;k.age=t-k.start;if(k.age>=KRAMPUS_SECONDS)this.krampus=null;else{krampusParts(k,t,(key,m)=>this.addMatrix(key,m));if(k.age<.8)for(const e of burstParticles([0,1,2].map(i=>({kind:'bonk',x:k.x,z:k.z,age:k.age/.8,seq:31+i*7})),30))this.add(e.key,e.x,e.y*.8,e.z,e.angle,e.scale*1.8);}}
  if(nw){
   if(nw.santa&&Math.hypot(nw.santa.x-eye[0],nw.santa.z-eye[2])<95)santaParts(nw.santa,t,add);
   for(const [x,z] of PARKED)if(Math.hypot(x-eye[0],z-eye[2])<95)sleighTeamParts(x,0,z,Math.PI/2,t,0,add,{big:true});
   if(nw.flight!==null&&nw.flight!==undefined){const f=santaFlight(nw.flight);if(Math.hypot(f.x-eye[0],f.z-eye[2])<170){sleighTeamParts(f.x,f.y,f.z,f.a,t,0,add,{big:true,flying:true,pitch:f.pitch});flyingSantaParts(f,t,add);
    const c=Math.cos(f.a),s=Math.sin(f.a);for(let i=0;i<14;i++){const k=i+((t*6)%1),wob=Math.sin(t*5+i)*.4;this.add('star',f.x-s*(2+k*1.1)+c*wob,f.y+.4+Math.sin(t*3+i)*.3+k*.05,f.z-c*(2+k*1.1)-s*wob,t*3+i,.7*(1-i/14));}}}
   for(const q of nw.tosses||[])if(Math.hypot(q[2]-eye[0],q[3]-eye[2])<120){const f=tossFlight(q);this.addMatrix('fir:tree',partMatrix(f.x,f.y,f.z,f.a,f.pitch,f.roll,.9));}
  }
  // rc.12: snowmen, the balls being rolled and the ceremony fireworks.
  const fe=this.festive;
  if(fe){for(const s of fe.snowmen||[])if(Math.hypot(s[1]-eye[0],s[2]-eye[2])<95)snowmanParts(s,t,add);
   if(fe.rolling)for(const p of list)if(p.ball>0&&Math.hypot(p.x-eye[0],p.z-eye[2])<85)add('snow:ball',rolledBallMatrix(p,p.ball,p.roll||0));
   if(Number.isFinite(fe.fireworks))fireworks(fe.fireworks,(c,x,y,z,s)=>this.add('spark:'+c,x,y,z,0,s));}
  // rc.14: light stages and top star at the tree, pop-up targets and the snow king's crown.
  plazaParts(this.plaza,t,add);cannonParts(this.gaudi,add);snowfightParts(this.snowfight,t,add);bonusParts(this.bonus,t,add);
  // rc.15: snow bollards and comets on the ice, treasure chests and light beams, hurdles.
  parcoursParts(this.parcours,t,add);
  // rc.16: the number line in the quiz with the own guess and the answer, snow forts.
  arenaParts(this.arena,t,add);
  // Snowfall: three depth layers with drift and flutter, wrapped around the camera.
  // rc.18 Schneesturm: more and faster flakes, slanted by the wind, and a closer fog.
  const wind=Math.sin(t*.13)*.6,storm=this.storm,sk=storm?.k||0,[wx,wz]=storm?.wind||[0,0],flakes=Math.min(440,Math.round(this.quality.snow*(1+1.6*sk)));
  if(Math.abs(sk-this.stormFog)>.01){this.stormFog=sk;this.applyFog();}
  for(let i=0;i<flakes;i++){const speed=(.55+(i%5)*.16)*(1+1.3*sk),r=4+((i*7.31)%1)*24,ang=i*2.39996,fall=((i*3.13-t*speed)%18+18)%18,drift=(18-fall)*wind*.35*(1-sk)+Math.sin(t*1.7+i)*.25,gust=(9-fall)*sk*1.2;
   this.add('flake',eye[0]+Math.cos(ang)*r+drift+wx*gust,fall,eye[2]+Math.sin(ang)*r+Math.cos(t*1.3+i)*.2+wz*gust,t*(1+i%3),(.75+(i%4)*.22)*(1+.45*sk));}
  if(this.poolMaterial.alpha>.01)for(const [x,z,s] of this.pools)if(Math.hypot(x-eye[0],z-eye[2])<85)this.add('pool',x,.1,z,0,s);
  if(this.haloMaterial.alpha>.01)for(const [x,y,z,s] of this.halos){const d=Math.hypot(x-eye[0],z-eye[2]);if(d<95)this.add('halo',x,y,z,Math.atan2(eye[0]-x,eye[2]-z),s*(1+Math.sin(t*2+x)*.04)*(1+d/90));}
  for(const g of this.groups.values()){g.mesh.isVisible=g.count>0;g.mesh.thinInstanceCount=g.count;if(g.count){if(typeof g.mesh.thinInstancePartialBufferUpdate==='function')g.mesh.thinInstancePartialBufferUpdate('matrix',g.matrices.subarray(0,g.count*16),0);else g.mesh.thinInstanceBufferUpdated('matrix');}}
  if(this.w!==this.canvas.clientWidth||this.h!==this.canvas.clientHeight){this.w=this.canvas.clientWidth;this.h=this.canvas.clientHeight;this.engine.resize();}
  // Keep the shadow square centered just ahead of the camera target, snapped to texels.
  if(this.shadows){const size=this.quality.shadowSize,d=this.sun.direction,fx=at[0]+(at[0]-eye[0])*.6,fz=at[2]+(at[2]-eye[2])*.6,step=size/this.quality.shadow*2,cx=Math.round(fx/step)*step,cz=Math.round(fz/step)*step;
   this.sun.position.set(cx-d.x*80,-d.y*80,cz-d.z*80);this.sun.orthoLeft=-size/2;this.sun.orthoRight=size/2;this.sun.orthoTop=size/2;this.sun.orthoBottom=-size/2;}
  this.camera.position.set(...eye);this.camera.setTarget(new this.B.Vector3(...at));this.scene.render();this.matrix=this.scene.getTransformMatrix().m;return true;
 }
}
