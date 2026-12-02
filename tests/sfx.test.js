import {test} from 'node:test';
import assert from 'node:assert/strict';
import {SFX_PRESETS,spatialMix,ChaosSfx} from '../public/sfx.js';
test('distinct finite short weapon effects and bounded envelopes',()=>{
 const names=['throw','snowstorm','giftlauncher','triple','snowhit','giftpop','bonk','horn','springpad','surpriseConfetti','bonus'];for(const k of names)assert.ok(SFX_PRESETS[k]?.length>0,k);
 assert.notDeepEqual(SFX_PRESETS.snowstorm,SFX_PRESETS.giftlauncher);assert.notDeepEqual(SFX_PRESETS.triple,SFX_PRESETS.snowstorm);
 for(const voices of Object.values(SFX_PRESETS))for(const [type,from,to,duration,volume,delay] of voices){assert.ok(['noise','sine','triangle','sawtooth','square'].includes(type));assert.ok([from,to,duration,volume,delay].every(Number.isFinite));assert.ok(from>0&&to>0&&duration>0&&duration<=.5&&volume>0&&volume<.2&&delay>=0&&delay+duration<1);}
});
test('spatial mixing is distance limited, orientation aware, and safe for invalid inputs',()=>{
 const me={x:0,z:0};assert.deepEqual(spatialMix(0,0,me),{gain:1,pan:0});assert.ok(spatialMix(10,0,me).gain<spatialMix(2,0,me).gain);assert.equal(spatialMix(36,0,me).gain,0);assert.equal(spatialMix(4,0,me).pan,-1);assert.equal(spatialMix(-4,0,me).pan,1);assert.ok(spatialMix(4,0,me,Math.PI).pan>.99);assert.equal(spatialMix(NaN,0,me).gain,0);
});
test('playback cap, stopped context, and source cleanup',()=>{
 const ends=[];const param=()=>({value:0,setValueAtTime(){},exponentialRampToValueAtTime(){}});const node=()=>({gain:param(),pan:param(),frequency:param(),connect(){},disconnect(){},start(){},stop(){ends.push(this);}});
 const c={state:'running',currentTime:0,sampleRate:48000,destination:{},createGain:node,createDynamicsCompressor:node,createBuffer:(c,n)=>({getChannelData:()=>new Float32Array(n)}),createStereoPanner:node,createBufferSource:node,createOscillator:node,createBiquadFilter:node};const player=new ChaosSfx(c);
 for(let i=0;i<24;i++)assert.equal(player.play('snowstorm',{gain:1,pan:0}),true);
 assert.equal(player.play('snowstorm',{gain:1,pan:0}),false);assert.equal(player.active,24);ends.splice(0).forEach(n=>n.onended());assert.equal(player.active,0);assert.equal(player.play('toString',{gain:1}),false);assert.equal(player.play('bonk',{gain:0}),false);c.state='suspended';assert.equal(player.play('horn',{gain:1}),false);
});
