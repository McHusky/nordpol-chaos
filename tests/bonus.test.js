// rc.18 Bonus-Ereignisse: layout, the gift models and their fall, the HUD line, the storm view,
// Santa's flight mirrored by the server, sounds and the wiring.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {BONUS,BONUS_FLIGHT,BONUS_NAMES,bonusMeshes,bonusParts,giftHeight,bonusLine,stormView} from '../public/bonus.js';
import {santaFlight,SANTA_FLIGHT_SECONDS,SANTA_DROP_AGE,SANTA_FLIGHT_SPEED} from '../public/santa.js';
import {SFX_PRESETS} from '../public/sfx.js';
import {burstParticles} from '../public/visuals.js';

const src=f=>readFileSync(new URL('../public/'+f,import.meta.url),'utf8');

test('the layout: one event per discipline, never in the quiz, gifts along Santa\'s flight',()=>{
 assert.ok(BONUS.chance>0&&BONUS.chance<=1&&BONUS.window[0]>0&&BONUS.window[1]<1&&BONUS.window[0]<BONUS.window[1]);
 for(const k of ['golden','storm','santa']){assert.ok(BONUS[k].games.length>0,k);assert.ok(!BONUS[k].games.includes('quiz'),k);assert.ok(BONUS_NAMES[k]);}
 assert.ok(!BONUS.golden.games.includes('sleigh'),'placings in the sleigh race are not points per action');
 assert.ok(BONUS.golden.seconds>=30&&BONUS.storm.seconds>=10&&BONUS.storm.wind>2);
 const S=BONUS.santa;assert.ok(S.gifts[0]>=4&&S.gifts[1]<=20&&S.points.gold>S.points.gift&&S.drop[0]<SANTA_DROP_AGE&&S.drop[1]>SANTA_DROP_AGE);
 // The server places the gifts with these numbers; they must match the flight the client draws.
 assert.equal(BONUS_FLIGHT.seconds,SANTA_FLIGHT_SECONDS);assert.equal(BONUS_FLIGHT.drop,SANTA_DROP_AGE);assert.equal(BONUS_FLIGHT.speed,SANTA_FLIGHT_SPEED);
 for(const age of [S.drop[0],SANTA_DROP_AGE,S.drop[1]]){const f=santaFlight(age),k=age-BONUS_FLIGHT.drop;
  assert.ok(Math.abs(f.x-BONUS_FLIGHT.dir[0]*BONUS_FLIGHT.speed*k)<1e-9&&Math.abs(f.z-(BONUS_FLIGHT.z+BONUS_FLIGHT.dir[1]*BONUS_FLIGHT.speed*k))<1e-9);
  assert.ok(f.y>=BONUS_FLIGHT.height&&f.y-BONUS_FLIGHT.height<1,'gifts start just under the sleigh');}
});

test('gifts: finite models, they fall from the sleigh and then lie on the snow with a ring',()=>{
 for(const [k,g] of bonusMeshes()){assert.ok(g.a.length>0&&g.a.every(Number.isFinite),k);for(let i=0;i<g.a.length;i+=9)assert.ok(g.a[i+1]>=-.01&&g.a[i+1]<.7&&Math.hypot(g.a[i],g.a[i+2])<.75,k);}
 const fall=BONUS.santa.fall;
 assert.equal(giftHeight(0),BONUS_FLIGHT.height);assert.ok(giftHeight(fall/2)<BONUS_FLIGHT.height&&giftHeight(fall/2)>0);
 assert.ok(giftHeight(fall+2)<.1,'resting');assert.ok(giftHeight(fall+.17)>.2,'a little bounce on landing');
 const out=[];bonusParts({gifts:[[1,4,5,'gift',.3],[2,-3,8,'gold',fall+3]]},2,(k,m)=>{assert.ok(m.length===16&&m.every(Number.isFinite),k);out.push([k,m]);});
 assert.deepEqual(out.map(([k])=>k),['bonus:gift','bonus:gold','bonus:ring']);assert.ok(out[0][1][13]>5,'still falling');assert.ok(Math.abs(out[1][1][12]+3)<1e-9&&Math.abs(out[1][1][14]-8)<1e-9);
 const none=[];bonusParts(null,0,k=>none.push(k));assert.deepEqual(none,[]);
});

test('the banner and the storm view',()=>{
 assert.equal(bonusLine(null),'');assert.equal(bonusLine(['nope',3,0]),'');
 assert.equal(bonusLine(['golden',41.2,0]),'✨ Goldene Minute · alle Punkte ×2 · noch 42 s');
 assert.match(bonusLine(['storm',3,1]),/Schneesturm · der Wind treibt die Schneebälle ab · noch 3 s/);
 assert.match(bonusLine(['santa',20,0]),new RegExp(`Bescherung · Geschenke einsammeln \\+${BONUS.santa.points.gift} · goldene \\+${BONUS.santa.points.gold}`));
 assert.equal(stormView(['golden',10,0]),null);assert.equal(stormView(null),null);
 const s=stormView(['storm',10,Math.PI/2],5);assert.equal(s.k,1);assert.ok(Math.abs(s.wind[0]-1)<1e-9&&Math.abs(s.wind[1])<1e-9);
 assert.equal(stormView(['storm',10,0],1).k,.5,'eases in');assert.equal(stormView(['storm',.5,0],9).k,.25,'eases out');assert.equal(stormView(['storm',-1,0],9).k,0);
});

test('sounds, bursts and the wiring in game.js, the renderer, the page and the server',()=>{
 for(const k of ['golden','storm','present'])assert.ok(SFX_PRESETS[k],k);
 assert.ok(burstParticles([{kind:'present',x:0,z:0,age:.3,seq:1}]).every(q=>q.key.startsWith('confetti:')));
 const game=src('game.js'),bab=src('babylon-renderer.js'),html=src('index.html'),css=src('style.css'),srv=readFileSync(new URL('../server.py',import.meta.url),'utf8');
 assert.match(game,/renderer\.bonus=bonusView\(t\);renderer\.storm=bonusStorm\(t\);/);assert.match(game,/fallbackBonus\(m,eye,frameTime\)/);assert.match(game,/renderKrampus\(s\);renderBonus\(s\);/);
 assert.match(game,/const GLOBAL_SFX=\['golden','storm'\]/);assert.match(game,/'✨ Goldene Minute · Punkte ×2'/);
 assert.match(bab,/bonusParts\(this\.bonus,t,add\)/);assert.match(bab,/this\.quality\.snow\*\(1\+1\.6\*sk\)/);assert.match(bab,/\(1-\.55\*k\)/);
 assert.match(html,/<div id="hud" hidden><div id="bonusGlow" aria-hidden="true"><\/div>/);assert.match(html,/<div id="bonusBar" role="status" hidden><\/div>/);
 assert.match(css,/#bonusBar\[data-kind=golden\]/);assert.match(css,/prefers-reduced-motion/);
 assert.match(srv,/'bonus':self\.bonus_data\(t\),'bonusGifts':/);assert.match(srv,/self\.sound\('present',/);assert.match(srv,/self\.stretch or self\.bonus_on\('golden'\)/);
});
