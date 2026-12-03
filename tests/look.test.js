// rc.10 "Look & Feel": plaza, tree, festive light colours, elves, fonts and HUD markup.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Mesh,world,plaza,christmasTree,treeRadius,treeTips,TREE_TIERS,treeStar} from '../public/engine.js';
import {vivid,GLOW_COLORS,splitByColors,SKY} from '../public/atmosphere.js';
import {avatarMeshes,SKINS} from '../public/avatar.js';
import {winterDetails} from '../public/visuals.js';

const hex=c=>{const n=parseInt(c.slice(1),16);return [(n>>16&255)/255,(n>>8&255)/255,(n&255)/255];};
const same=(a,b)=>a.every((v,i)=>Math.abs(v-b[i])<1e-6);
const sat=([r,g,b])=>(Math.max(r,g,b)-Math.min(r,g,b))/Math.max(r,g,b);

test('cobbled plaza is a flat, low decoration that stays on the plaza disk',()=>{
 const m=new Mesh();plaza(m);const a=m.a;
 assert.ok(a.length/27>3000,'expected a real cobble pattern');
 for(let i=0;i<a.length;i+=9){const r=Math.hypot(a[i],a[i+2]);assert.ok(r>=3.09&&r<=11.71,`stone at r=${r}`);assert.ok(a[i+1]>=.029&&a[i+1]<=.067,`stone at y=${a[i+1]}`);}
 // Elves' contact shadows (y=.075) and the footprints (y=.07) stay above every stone.
 assert.ok(Math.max(...a.filter((_,i)=>i%9===1))<.07);
 // The old pale 1.82 m slabs are gone from the plaza.
 const w=world().a,old=['#cadce7','#d7e5ee'].map(hex);let slabs=0;for(let i=0;i<w.length;i+=27)if(Math.hypot(w[i],w[i+2])<11&&old.some(c=>same(w.slice(i+6,i+9),c)))slabs++;
 assert.equal(slabs,0);
});

test('the new fir keeps the old envelope, so collected ornaments still sit on it',()=>{
 assert.equal(TREE_TIERS.length,5);
 for(let band=0;band<5;band++){const y=2.25+band*1.7,r=treeRadius(y),old=4.1-band*.75;assert.ok(r>.9&&r<4.2,`band ${band}: ${r}`);assert.ok(Math.abs(r+.3-old)<.65,`band ${band} drifted from the rc.9 slots`);}
 assert.equal(treeRadius(-1),0);assert.equal(treeRadius(12),0);
 const tips=treeTips();assert.equal(tips.length,50);assert.ok(tips.every(([x,y,z,i])=>Number.isFinite(x+y+z)&&Math.abs(y-(TREE_TIERS[i].base-.12))<1e-9));
 const m=new Mesh();christmasTree(m);treeStar(m,0,11.85,0);assert.ok(m.a.every(Number.isFinite));
 for(let i=0;i<m.a.length;i+=9){assert.ok(Math.hypot(m.a[i],m.a[i+2])<5.4);assert.ok(m.a[i+1]>-.01&&m.a[i+1]<12.9);}
 // The star is still split off as glowing geometry and the shaded tree is not.
 const {glow}=splitByColors(m,GLOW_COLORS);assert.ok(glow.a.length/27>=80);
});

test('festive bulbs get saturated colours while warm whites, windows and geometry stay unchanged',()=>{
 const m=new Mesh();m.tri([0,0,0],[1,0,0],[0,1,0],'#f47d8b');m.tri([0,0,0],[1,0,0],[0,1,0],'#ffe2a0');m.tri([0,0,0],[1,0,0],[0,1,0],'#000000');
 const before=m.a.slice();assert.equal(vivid(m),m);
 assert.ok(sat(m.a.slice(6,9))>sat(before.slice(6,9))+.1,'pink bulb did not get more saturated');
 assert.deepEqual(m.a.slice(27,54),before.slice(27,54));assert.deepEqual(m.a.slice(54),before.slice(54));
 for(let i=0;i<m.a.length;i+=9){assert.deepEqual(m.a.slice(i,i+6),before.slice(i,i+6));for(const c of m.a.slice(i+6,i+9))assert.ok(c>=0&&c<=1);}
 // The tree carries bulbs in at least four colours, not only warm white.
 const lights=winterDetails().lights.a,colors=new Set();for(let i=0;i<lights.length;i+=9)colors.add(lights.slice(i+6,i+9).map(v=>v.toFixed(3)).join());
 assert.ok(colors.size>=6);
});

test('blue-hour palettes are saturated but keep the lit-snow budget',()=>{
 const t=SKY.twilight;assert.ok(sat(hex(t.fog))>.35,'twilight fog is washed out again');assert.ok(sat(hex(t.zenith))>.5);
 for(const [w,p] of Object.entries(SKY)){const cos=-p.sun[1]/Math.hypot(...p.sun);assert.ok(p.hemi+p.sunPower*cos<1.15,w);assert.ok(p.exposure>=1.15&&p.exposure<=1.35,w);}
});

test('elves have hair behind the face and no box-shaped legs or coat hems',()=>{
 const lib=avatarMeshes();
 for(const s of SKINS){const a=lib.get('elf:head:'+s).a;let back=null,z=Infinity;for(let i=0;i<a.length;i+=9)if(a[i+2]<z){z=a[i+2];back=a.slice(i+6,i+9);}assert.ok(!same(back,hex(s)),`bald back of head for ${s}`);}
 // Box faces are axis-aligned planes; the rounded parts must be mostly curved surfaces.
 for(const key of ['elf:leg','elf:coat:#d44e47','elf:outfit:royal','elf:outfit:baker']){
  const a=lib.get(key).a;let axis=0,n=0;
  for(let i=0;i<a.length;i+=27,n++){const u=[0,1,2].map(k=>a[i+9+k]-a[i+k]),v=[0,1,2].map(k=>a[i+18+k]-a[i+k]),c=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],l=Math.hypot(...c)||1;if(c.some(x=>Math.abs(x/l)>.999))axis++;}
  assert.ok(axis/n<.2,`${key} still looks boxy (${Math.round(axis/n*100)} % flat faces)`);
 }
});

test('UI fonts are served locally under the OFL with system fallbacks',()=>{
 const pkg=JSON.parse(readFileSync('package.json','utf8'));
 assert.equal(pkg.dependencies['@fontsource-variable/fredoka'],'5.3.0');assert.equal(pkg.dependencies['@fontsource-variable/nunito'],'5.3.0');
 const vendor=readFileSync('scripts/vendor.mjs','utf8');
 assert.match(vendor,/for\(const font of \['fredoka','nunito'\]\)/);assert.match(vendor,/latin-wght-normal\.woff2/);assert.match(vendor,/LICENSE`,`public\/vendor\/fonts\/\$\{font\.toUpperCase\(\)\}-OFL\.txt/);
 const css=readFileSync('public/style.css','utf8');
 for(const f of ['fredoka','nunito'])assert.match(css,new RegExp(`url\\('vendor/fonts/${f}\\.woff2'\\) format\\('woff2'\\)`));
 assert.equal((css.match(/font-display:swap/g)||[]).length,2);
 assert.match(css,/--body:'Nunito',system-ui/);assert.match(css,/--display:'Fredoka','Nunito',system-ui/);
 assert.doesNotMatch(css,/@import|fonts\.googleapis|url\(['"]?https?:/,'no external font or stylesheet hosts');
 // Glass blur over the WebGL canvas is reserved for "high".
 const rc10=css.slice(css.indexOf('rc.10 Look & Feel'));assert.ok(rc10.length>1000);
 for(const rule of rc10.match(/[^}]*backdrop-filter:blur[^}]*/g)||[])assert.match(rule,/data-quality="high"/);
});

test('HUD keeps every control players and the browser tests rely on',()=>{
 const html=readFileSync('public/index.html','utf8');
 for(const id of ['captureMouse','controlsToggle','controlKeys','mouseSensitivity','invertMouse','population','hostDuration','hostMode','hostTeams','teamBar','ranking','task','minimap'])assert.match(html,new RegExp(`id="${id}"`),id);
 assert.match(html,/id="controlsToggle"[^>]*aria-expanded="true"[^>]*aria-controls="controlKeys"/);
 assert.equal((html.match(/class="quality"/g)||[]).length,2);assert.equal((html.match(/class="sound-toggle"/g)||[]).length,2);
 assert.equal((html.match(/data-emote="/g)||[]).length,4);
 const start=html.indexOf('id="controlKeys"'),keys=html.slice(start,html.indexOf('<details',start));
 assert.equal((keys.match(/<kbd>/g)||[]).length,19,'every key binding is still listed');
 const css=readFileSync('public/style.css','utf8');assert.match(css,/#controls\.compact \.keys\{display:none\}/);
 const game=readFileSync('public/game.js','utf8');assert.match(game,/localStorage\.setItem\('chaosControls',open\?'open':'closed'\)/);assert.match(game,/foldControlsLater\(\);/);
});
