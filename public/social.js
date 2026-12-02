import {RoomVoice} from './voice.js';
const $=id=>document.getElementById(id);
const make=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;};
export const TOY_NAMES={snowstorm:'Schneeball-Minigun',giftlauncher:'Geschenkewerfer',triple:'Dreifach-Blaster'};
export const EMOTE_LABELS={wave:'👋 Winken',dance:'💃 Tanzen',cheer:'🙌 Jubeln',bow:'🎩 Verbeugen',clap:'👏 Klatschen',laugh:'😂 Lachen',dab:'😎 Dab',flex:'💪 Muskeln zeigen',shiver:'🥶 Frieren',facepalm:'🤦 Facepalm',heart:'🫶 Herz',twirl:'🌀 Pirouette'};
export class SocialUI {
 constructor({send,emote,release,identity}){
  this.send=send;this.emote=emote;this.release=release;this.identity=identity;this.chatSeq=0;this.listKey='';this.players=[];this.speakers=[];this.scareTimer=null;this.voice=new RoomVoice(text=>{$('voiceStatus').textContent=text;this.refreshMic();});
  this.unseen=0;this.scareOff=false;try{this.scareOff=localStorage.getItem('chaosScareOff')==='true';}catch{}$('scareOff').checked=this.scareOff;
  $('scareOff').onchange=()=>{this.scareOff=$('scareOff').checked;try{localStorage.setItem('chaosScareOff',String(this.scareOff));}catch{}if(this.scareOff)$('krampus').hidden=true;};
  $('openChat').onclick=()=>this.toggle('chat');$('openPlayers').onclick=()=>this.toggle('players');$('openEmotes').onclick=()=>this.toggle('emotes');
  for(const el of document.querySelectorAll('[data-close-social]'))el.onclick=()=>this.close();
  $('voiceListen').onclick=async()=>{if(this.voice.voiceEnabled){this.voice.leave(true);this.refreshMic();this.renderPlayers(true);return;}try{const {room,token}=this.identity();await this.voice.start(room,token);this.refreshMic();this.renderPlayers(true);}catch(e){this.voice.leave();$('voiceStatus').textContent='Audio nicht verfügbar: '+e.message;this.refreshMic();}};
  $('voiceMic').onclick=async()=>{const btn=$('voiceMic');btn.disabled=true;try{await this.voice.enableMic();}catch(e){$('voiceStatus').textContent=e.message;}finally{this.refreshMic();}};
  $('voiceAll').onclick=()=>{this.voice.setAll(!this.voice.all);this.renderPlayers(true);};
  $('chatForm').onsubmit=e=>{e.preventDefault();const input=$('chatInput'),text=input.value.trim();if(text){this.send({t:'chat',text});input.value='';}};
  $('chatInput').addEventListener('focus',()=>this.release());
  for(const [kind,text] of Object.entries(EMOTE_LABELS)){const b=make('button','',text);b.type='button';b.dataset.socialEmote=kind;b.onclick=()=>{this.emote(kind);this.close();};$('emoteGrid').append(b);}
  this.refreshMic();
 }
 refreshMic(){const v=this.voice;$('voiceListen').textContent=v.voiceEnabled?'Sprachchat verlassen':'Sprachchat beitreten';$('voiceMic').disabled=!v.voiceEnabled;$('voiceMic').textContent=v.microphone?'Mikrofon deaktivieren':'Mikrofon freigeben';$('talkIndicator').textContent=v.ptt?'🎙 DU SPRICHST':v.microphone?'🎙 T halten':'🎙 aus';$('talkIndicator').classList.toggle('speaking',v.ptt);}
 talk(on){this.voice.setTalk(on);this.refreshMic();}
 open(which){this.release();if(document.pointerLockElement)document.exitPointerLock();for(const id of ['chat','players','emotes'])$(id+'Drawer').hidden=id!==which;if(which==='chat'){this.unseen=0;this.badge();$('chatInput').focus();$('chatLog').scrollTop=$('chatLog').scrollHeight;}if(which==='players')this.renderPlayers(true);}
 toggle(which){if(!$(which+'Drawer').hidden)this.close();else this.open(which);}
 close(){for(const id of ['chat','players','emotes'])$(id+'Drawer').hidden=true;document.activeElement?.blur?.();this.release();}
 badge(){$('chatBadge').textContent=this.unseen?String(Math.min(this.unseen,99)):'';}
 apply(state){
  const known=new Set(state.p.map(p=>p[0]));for(const pid of this.voice.muted)if(!known.has(pid))this.voice.muted.delete(pid);this.players=state.p.filter(p=>p[10]);this.speakers=state.voiceActive||[];
  this.renderPlayers();this.receiveChat(state.chat||[]);
  const active=new Set(this.players.map(p=>p[0]));for(const pid of this.voice.peers.keys())if(!active.has(pid))this.voice.stopPlayback(pid);
 }
 receiveChat(entries){const log=$('chatLog');let changed=false;
  for(const [seq,pid,name,text] of entries){if(seq<=this.chatSeq)continue;this.chatSeq=seq;const row=make('div','chat-line');const title=make('b','',name+': ');row.append(title,document.createTextNode(text));log.append(row);while(log.children.length>60)log.firstElementChild.remove();changed=true;if($('chatDrawer').hidden&&pid!==this.identity().id)this.unseen++;}
  if(changed){log.scrollTop=log.scrollHeight;this.badge();}
 }
 renderPlayers(force=false){const key=JSON.stringify([this.players.map(p=>[p[0],p[1],p[2]]),this.speakers,[...this.voice.muted],this.voice.all]);if(!force&&this.listKey===key)return;this.listKey=key;
  const self=this.identity().id,root=$('playerList');$('playerCount').textContent=`${this.players.length} Wichtel im Raum`;$('voiceAll').textContent=this.voice.all?'Alle wieder hören':'Alle stumm';$('voiceAll').setAttribute('aria-pressed',String(this.voice.all));
  const existing=new Map([...root.children].map(r=>[r.dataset.pid,r]));for(const [pid,name,color] of this.players){let row=existing.get(pid);if(!row){row=make('div','player-row');row.dataset.pid=pid;row.append(make('i','player-dot'),make('span','player-name'),make('span','voice-dot'),make('button','mute-one'));root.append(row);row.lastChild.type='button';row.lastChild.onclick=()=>{this.voice.setMuted(pid,!this.voice.muted.has(pid));this.renderPlayers(true);};}existing.delete(pid);row.children[0].style.background=color;row.children[1].textContent=name+(pid===self?' (du)':'');row.children[2].textContent=this.speakers.includes(pid)?'🎙':'';const b=row.lastChild;const muted=this.voice.muted.has(pid);b.hidden=pid===self;b.disabled=this.voice.all;b.textContent=muted?'🔇':'🔊';b.title=muted?'Stummschaltung aufheben':name+' stummschalten';b.setAttribute('aria-label',b.title);b.setAttribute('aria-pressed',String(muted||this.voice.all));}
  for(const r of existing.values())r.remove();
 }
 scare(){if(this.scareOff||document.hidden)return;clearTimeout(this.scareTimer);const el=$('krampus');el.hidden=true;void el.offsetWidth;el.hidden=false;this.scareTimer=setTimeout(()=>{el.hidden=true;},2200);}
 welcome(room,token,entries=[]){this.voice.reconnect(room,token);this.receiveChat(entries);this.refreshMic();}
 leave(){this.voice.leave();this.close();this.players=[];this.speakers=[];this.chatSeq=0;this.listKey='';this.unseen=0;$('chatLog').replaceChildren();$('playerList').replaceChildren();this.badge();clearTimeout(this.scareTimer);$('krampus').hidden=true;}
}
