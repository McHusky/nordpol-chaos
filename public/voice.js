// Independent, opt-in room audio. 16 kHz, 8-bit companded mono, 40 ms frames.
export const VOICE_RATE=16000, VOICE_FRAME=640;
export function decodeVoice(byte){const v=(byte-128)/127;return Math.sign(v)*(Math.pow(256,Math.min(1,Math.abs(v)))-1)/255;}
export class RoomVoice {
 constructor(status){this.status=status;this.muted=new Set();this.all=false;this.peers=new Map();this.ctx=null;this.ws=null;this.room='';this.token='';this.ptt=false;this.microphone=false;this.generation=0;this.voiceEnabled=false;this.retry=null;}
 async start(room,token){
  if(this.room!==room||this.token!==token){const muted=new Set(this.muted),all=this.all;this.leave();this.muted=muted;this.all=all;}
  this.room=room;this.token=token;
  if(!this.ctx){this.ctx=new (window.AudioContext||window.webkitAudioContext)();this.master=this.ctx.createDynamicsCompressor();this.master.connect(this.ctx.destination);}
  await this.ctx.resume();this.voiceEnabled=true;this.connect();
 }
 connect(){
  if(!this.voiceEnabled||!this.room||!this.token||this.ws&&this.ws.readyState<2)return;
  const ws=this.ws=new WebSocket(`${location.protocol==='https:'?'wss:':'ws:'}//${location.host}/voice`);ws.binaryType='arraybuffer';
  ws.onopen=()=>{if(ws===this.ws)ws.send(JSON.stringify({room:this.room,token:this.token}));};
  ws.onmessage=e=>{if(ws!==this.ws)return;if(typeof e.data==='string'){try{const m=JSON.parse(e.data);if(m.t==='ready'){this.sendMute();this.status(`Verbunden · max. ${m.maxTalkers} gleichzeitig · ${this.microphone?'T zum Sprechen':'nur Zuhören'}`);}if(m.t==='busy')this.status('Gerade sprechen zu viele Wichtel. Kurz warten.');}catch{}return;}this.play(e.data);};
  ws.onclose=()=>{if(ws!==this.ws)return;this.ws=null;this.setTalk(false);this.stopPlayback();if(this.voiceEnabled){this.status('Voice getrennt · neuer Versuch …');this.retry=setTimeout(()=>this.connect(),1800);}};
  ws.onerror=()=>{};
 }
 async enableMic(){
  if(this.microphone){this.disableMic();return;}
  if(!window.isSecureContext||!navigator.mediaDevices?.getUserMedia||!this.ctx?.audioWorklet)throw Error('Mikrofon benötigt vertrauenswürdiges HTTPS oder localhost.');
  const gen=++this.generation;let stream;
  try{
   stream=await navigator.mediaDevices.getUserMedia({video:false,audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true,channelCount:1}});
   if(gen!==this.generation||!this.voiceEnabled){stream.getTracks().forEach(t=>t.stop());return;}
   await this.ctx.audioWorklet.addModule('/assets/voice-capture.js');
   if(gen!==this.generation||!this.voiceEnabled){stream.getTracks().forEach(t=>t.stop());return;}
   this.stream=stream;this.source=this.ctx.createMediaStreamSource(stream);this.capture=new AudioWorkletNode(this.ctx,'northpole-capture',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[1]});
   // Worklet outputs silence; connecting to destination keeps the processing graph alive.
   this.source.connect(this.capture);this.capture.connect(this.ctx.destination);
   this.capture.port.onmessage=e=>{const ws=this.ws;if(this.ptt&&this.microphone&&ws?.readyState===WebSocket.OPEN&&ws.bufferedAmount<VOICE_FRAME*4&&e.data instanceof ArrayBuffer&&e.data.byteLength===VOICE_FRAME)ws.send(e.data);};
   this.microphone=true;for(const track of stream.getAudioTracks()){track.enabled=false;track.onended=()=>this.disableMic();}
   this.status('Mikrofon bereit · T gedrückt halten');
  }catch(e){stream?.getTracks().forEach(t=>t.stop());this.disableMic();throw e;}
 }
 setTalk(on){on=!!on&&this.microphone&&this.voiceEnabled&&this.ws?.readyState===WebSocket.OPEN;if(this.ptt===on)return;this.ptt=on;
  for(const t of this.stream?.getAudioTracks()||[])t.enabled=on;this.capture?.port.postMessage({active:on});
  if(!on&&this.ws?.readyState===WebSocket.OPEN)this.ws.send(JSON.stringify({t:'stop'}));
 }
 disableMic(){this.generation++;this.setTalk(false);this.microphone=false;this.stream?.getTracks().forEach(t=>{t.onended=null;t.stop();});this.source?.disconnect();this.capture?.disconnect();if(this.capture)this.capture.port.onmessage=null;this.stream=this.source=this.capture=null;this.status(this.voiceEnabled?'Mikrofon aus · nur Zuhören':'Sprachchat ist aus · T zum Sprechen nach Mikrofonfreigabe.');}
 sendMute(){if(this.ws?.readyState===WebSocket.OPEN)this.ws.send(JSON.stringify({t:'mute',ids:[...this.muted].slice(0,100),all:this.all}));}
 setMuted(id,on){if(on)this.muted.add(id);else this.muted.delete(id);if(on)this.stopPlayback(id);this.sendMute();}
 setAll(on){this.all=!!on;if(on)this.stopPlayback();this.sendMute();}
 stopPlayback(id=null){for(const [k,p] of this.peers){if(id!==null&&k!==id)continue;for(const node of p.nodes){try{node.stop();}catch{}node.disconnect();}p.gain.disconnect();this.peers.delete(k);}}
 play(data){if(this.all||!this.ctx||this.ctx.state!=='running'||!(data instanceof ArrayBuffer)||data.byteLength!==VOICE_FRAME+8)return;
  const bytes=new Uint8Array(data),id=String.fromCharCode(...bytes.slice(0,8));if(this.muted.has(id))return;let p=this.peers.get(id);if(!p){const gain=this.ctx.createGain();gain.gain.value=.65;gain.connect(this.master);p={gain,next:0,nodes:new Set()};this.peers.set(id,p);}
  const now=this.ctx.currentTime;if(p.next-now>.30)return;const start=p.next<now+.005?now+.055:p.next;
  const b=this.ctx.createBuffer(1,VOICE_FRAME,VOICE_RATE),out=b.getChannelData(0);for(let i=0;i<VOICE_FRAME;i++)out[i]=decodeVoice(bytes[i+8]);
  const src=this.ctx.createBufferSource();src.buffer=b;src.connect(p.gain);p.nodes.add(src);src.onended=()=>{p.nodes.delete(src);src.disconnect();};src.start(start);p.next=start+VOICE_FRAME/VOICE_RATE;
 }
 reconnect(room,token){if(this.room!==room||this.token!==token){this.leave();this.room=room;this.token=token;return;}if(this.voiceEnabled){clearTimeout(this.retry);this.ws?.close();this.ws=null;this.connect();}}
 leave(preserve=false){const room=this.room,token=this.token,muted=new Set(this.muted),all=this.all;this.voiceEnabled=false;clearTimeout(this.retry);this.disableMic();this.stopPlayback();const ws=this.ws;this.ws=null;ws?.close();this.ctx?.close().catch(()=>{});this.ctx=null;this.room=this.token='';this.muted.clear();this.all=false;if(preserve){this.room=room;this.token=token;this.muted=muted;this.all=all;}}
}
