// Runs in the browser's audio rendering thread. Resample by box averaging,
// compand into one byte/sample; no dependency, no recording, no raw mic output.
class NorthpoleCapture extends AudioWorkletProcessor {
 constructor(){super();this.active=false;this.frame=new Uint8Array(640);this.index=0;this.acc=0;this.count=0;this.phase=0;this.port.onmessage=e=>{this.active=e.data.active===true;this.index=0;this.acc=this.count=this.phase=0;};}
 process(inputs){const samples=inputs[0]?.[0];if(!this.active||!samples)return true;
  for(const v of samples){this.acc+=v;this.count++;this.phase+=16000;if(this.phase>=sampleRate){this.phase-=sampleRate;const x=Math.max(-1,Math.min(1,this.acc/this.count));this.acc=this.count=0;this.frame[this.index++]=128+Math.round(Math.sign(x)*127*Math.log1p(255*Math.abs(x))/Math.log(256));if(this.index===640){this.port.postMessage(this.frame.buffer,[this.frame.buffer]);this.frame=new Uint8Array(640);this.index=0;}}}
  return true;
 }
}
registerProcessor('northpole-capture',NorthpoleCapture);
