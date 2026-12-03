// rc.8: robust keys (remote-control taps), mouse spike filter and click-or-drag.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {HeldKeys,TAP_MS,FIRST_TAP_HOLD,REPEAT_TAP_HOLD,MOVE_KEYS,filterMouse,SPIKE_PX,ClickOrDrag,DRAG_START_PX} from '../public/input.js';
import {inputVector} from '../public/motion.js';
import {readFileSync} from 'node:fs';

function fakeClock(){const timers=new Map();let next=1,now=0;return {timers,schedule:(fn,ms)=>{const id=next++;timers.set(id,{fn,at:now+ms});return id;},cancel:id=>timers.delete(id),advance(ms){now+=ms;for(const [id,t] of [...timers])if(t.at<=now){timers.delete(id);t.fn();}}};}

test('normal key releases apply immediately and inputVector reads HeldKeys',()=>{
 const k=new HeldKeys();assert.equal(k.press('KeyW',100),true);assert.equal(k.press('KeyW',150),false);
 assert.ok(inputVector(k,0,0).z>.9);
 assert.equal(k.release('KeyW',260),true);assert.equal(k.has('KeyW'),false);assert.equal(inputVector(k,0,0).z,0);
});
test('instant remote-control taps keep a movement key held until the taps stop',()=>{
 const c=fakeClock();let released=[];const k=new HeldKeys(code=>released.push(code),c.schedule,c.cancel);
 assert.equal(k.press('KeyW',0),true);assert.equal(k.release('KeyW',1),false);assert.ok(k.has('KeyW'));
 c.advance(FIRST_TAP_HOLD-100);assert.ok(k.has('KeyW'),'bridges the gap before key repeat starts');
 // Repeated taps every 30 ms: never a fresh press, never released in between.
 let t=FIRST_TAP_HOLD-100;for(let i=0;i<20;i++){assert.equal(k.press('KeyW',t),false);assert.equal(k.release('KeyW',t+1),false);c.advance(30);t+=30;assert.ok(k.has('KeyW'));}
 c.advance(REPEAT_TAP_HOLD+5);assert.equal(k.has('KeyW'),false);assert.deepEqual(released,['KeyW']);
 assert.ok(TAP_MS<40&&MOVE_KEYS.includes('KeyD')&&!MOVE_KEYS.includes('KeyQ'));
});
test('action keys are never bridged and clear cancels pending releases',()=>{
 const c=fakeClock();const k=new HeldKeys(()=>{},c.schedule,c.cancel);
 k.press('KeyQ',0);assert.equal(k.release('KeyQ',1,false),true);assert.equal(k.press('KeyQ',2),true);
 k.press('KeyA',10);k.release('KeyA',11);assert.equal(c.timers.size,1);k.clear();assert.equal(c.timers.size,0);assert.equal(k.size,0);
});
test('mouse filter drops isolated spikes but keeps fast flicks',()=>{
 let f=filterMouse(3,SPIKE_PX*3,0);assert.deepEqual([f.dx,f.dy],[0,0]);
 f=filterMouse(f.previous,SPIKE_PX*2,10);assert.deepEqual([f.dx,f.dy],[SPIKE_PX*2,10],'second large delta of a flick passes');
 f=filterMouse(10,12,-4);assert.deepEqual([f.dx,f.dy],[12,-4]);
 f=filterMouse(0,NaN,1);assert.deepEqual([f.dx,f.dy],[0,0]);
});
test('a click captures the mouse, a drag turns the camera',()=>{
 const g=new ClickOrDrag();assert.equal(g.move(10,0),false,'no button held');
 g.down();g.move(1,1);assert.equal(g.up(),'click');
 g.down();assert.equal(g.move(DRAG_START_PX,0),true);assert.equal(g.up(),'drag');assert.equal(g.up(),'');
 g.down();g.cancel();assert.equal(g.up(),'');
});
test('Babylon scene input is detached so real mouse events reach the game',()=>{
 // Babylon's Scene attaches its own input on creation and cancels pointerdown, which suppresses
 // mousedown/mouseup and button-held mousemove: no click capture, click throw or drag turn.
 const src=readFileSync(new URL('../public/babylon-renderer.js',import.meta.url),'utf8');
 assert.match(src,/this\.scene\.preventDefaultOnPointerDown=this\.scene\.preventDefaultOnPointerUp=false;this\.scene\.detachControl\(\);/);
 assert.ok(!/attachControl\(/.test(src.replaceAll('detachControl(','')),'nothing re-attaches Babylon input');
 const game=readFileSync(new URL('../public/game.js',import.meta.url),'utf8');
 const failed=game.split('\n').find(line=>line.startsWith('function captureFailed(){'));
 assert.ok(failed&&/setTimeout\(.*document\.pointerLockElement!==cv/.test(failed),'capture failure is only reported when the lock really failed');
});
