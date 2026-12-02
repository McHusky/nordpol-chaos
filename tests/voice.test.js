import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import {decodeVoice,VOICE_FRAME,VOICE_RATE} from '../public/voice.js';
test('audio companding decode is bounded and symmetric',()=>{assert.equal(decodeVoice(128),0);assert.equal(decodeVoice(255),1);assert.equal(decodeVoice(1),-1);for(let i=1;i<128;i++)assert.ok(Math.abs(decodeVoice(i)+decodeVoice(256-i))<1e-8);});
test('audio worklet resamples 48 kHz to 16 kHz, sends nothing until push-to-talk and resets partial frame on release',()=>{
 let Processor;const frames=[];
 class Base {constructor(){this.port={onmessage:null,postMessage(data){frames.push(new Uint8Array(data));}};}}
 const code=readFileSync(new URL('../public/voice-capture.js',import.meta.url),'utf8');runInNewContext(code,{AudioWorkletProcessor:Base,registerProcessor:(_n,p)=>{Processor=p;},sampleRate:48000});
 const processor=new Processor();const feed=(n,v)=>{for(let i=0;i<n;i++)processor.process([[new Float32Array(128).fill(v)]]);};
 feed(30,.2);assert.equal(frames.length,0);processor.port.onmessage({data:{active:true}});feed(15,.2);assert.equal(frames.length,1);assert.equal(frames[0].length,VOICE_FRAME);assert.ok(Math.abs(decodeVoice(frames[0][0])-.2)<.01);processor.port.onmessage({data:{active:false}});feed(30,.2);assert.equal(frames.length,1);processor.port.onmessage({data:{active:true}});feed(14,.3);assert.equal(frames.length,1);feed(1,.3);assert.equal(frames.length,2);assert.ok(Math.abs(decodeVoice(frames[1][0])-.3)<.02);
});
