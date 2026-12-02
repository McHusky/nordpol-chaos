"""Local UI test using the legacy fallback and a synthetic WebSocket.
Not a substitute for browser_smoke.py, which requires the built image.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import mimetypes

ROOT=Path(__file__).resolve().parents[1]/'public'
MOCK=r'''
class MockSocket extends EventTarget {
 static OPEN=1;
 constructor(){super();this.readyState=1;this.pos=8;this.z=8;this.ticks=0;this.mode='classic';this.playlist=['tree','cookies','gifts','snowballs','snowman','ice','race','hunt','quiz'];window.mockSocket=this;setTimeout(()=>this.onopen?.(),10);}
 send(data){const m=JSON.parse(data);if(m.t==='create'){this.hat='tree';this.skin='#e9b38b';this.duration=m.duration;this.emit({t:'welcome',id:'self',token:'mock',room:'ABCDE'});this.timer=setInterval(()=>this.state(),100);}if(m.t==='chat')this.chat=[[1,'self','Browser Host',m.text]];if(m.t==='duration')this.duration=m.value;if(m.t==='input'){this.mx=m.x;this.mz=m.z;}if(m.t==='mode')this.mode=m.value;if(m.t==='playlist')this.playlist=m.value;if(m.t==='lock')this.locked=m.value;if(m.t==='pause')this.paused=true;if(m.t==='unpause')this.paused=false;if(m.t==='start')this.started=true;if(m.t==='emote')this.emote=m.kind;if(m.t==='ping')this.emit({t:'pong',id:m.id});}
 emit(m){setTimeout(()=>this.onmessage?.({data:JSON.stringify(m)}),0);}
 state(){this.pos+=(this.mx||0)*.6;this.z+=(this.mz||0)*.6;this.ticks++;this.emit({t:'state',room:'ABCDE',host:'self',duration:this.duration,phase:this.phase||(this.started?'free':'lobby'),game:this.game||'tree',paused:!!this.paused,locked:!!this.locked,mode:this.mode,playlist:this.playlist,modifier:'turbo',quiz:this.game==='quiz'?{index:0,text:'Testfrage?',answers:['A','B','C']}:null,progress:{self:[1,-1,-1]},round:1,rounds:this.duration/5,remaining:this.duration*60,phaseRemaining:25,ornaments:this.game==='tree'&&this.phase==='contest'?[[1,8,10,'gold'],[2,-18,18,'red'],[3,35,5,'blue']]:[],belt:this.game==='gifts'?[[1,0,34+Math.sin(this.ticks/5),-29,'red'],[2,1,39,-21,'blue'],[3,0,30,-29,'green']]:[],p:[['self','Browser Host','#d44e47',this.pos,this.z,0,0,this.item||'',0,0,1,this.hat,this.skin,this.emote||'',.4,0,this.work||0,'','',0,'royal'],['other','Other','#3da66d',9+Math.sin(this.ticks/5),9,0,1,'',0,0,1]],chat:this.chat||[],voiceActive:['other'],toyLoot:[[1,13,13,'snowstorm']],shots:[[1,10,8,1,'snowball']],stars:[],result:[],events:[]});}
 close(){clearInterval(this.timer);this.readyState=3;}
}
window.WebSocket=MockSocket;
'''
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-webgl'])
    page=browser.new_page(viewport={'width':1280,'height':800})
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    import re
    html=(ROOT/'index.html').read_text()
    html=re.sub(r'<script[^>]*>.*?</script>','',html,flags=re.S)
    html=re.sub(r'<link[^>]*stylesheet[^>]*>','',html)
    page.set_content(html)
    page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate(MOCK+"\nhistory.replaceState=()=>{};")
    sources={name:(ROOT/name).read_text() for name in ['world-layout.js','engine.js','motion.js','avatar.js','babylon-renderer.js','voice.js','social.js','game.js']}
    page.evaluate("""async sources=>{
      const urls={};for(const name of ['world-layout.js','engine.js','motion.js','avatar.js','babylon-renderer.js','voice.js','social.js','game.js']){
        let source=sources[name];for(const [dep,url] of Object.entries(urls))source=source.replaceAll("'./"+dep+"'",JSON.stringify(url));
        urls[name]=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
      }await import(urls['game.js']);
    }""",sources)
    page.wait_for_function('document.body.dataset.renderer',timeout=20000)
    expect(page.locator('body')).to_have_attribute('data-renderer','Software')
    page.locator('.quality').first.select_option('low')
    expect(page.locator('.random-wardrobe')).to_contain_text('4.608');Path('test-artifacts').mkdir(exist_ok=True);page.screenshot(path='test-artifacts/character-menu.png');page.locator('#name').fill('Browser Host');page.locator('#duration').select_option('240');page.locator('#create').click()
    expect(page.locator('#hud')).to_be_visible(timeout=20000)
    expect(page.locator('#population')).to_have_text('2 / 100 Wichtel',timeout=20000)
    page.locator('#openChat').click();page.locator('#chatInput').fill('Testnachricht <b>HTML</b>');page.locator('#chatForm button').click();expect(page.locator('#chatLog')).to_contain_text('Testnachricht <b>HTML</b>');page.locator('#chatDrawer [data-close-social]').click();page.locator('#openPlayers').click();expect(page.locator('#playerList .player-row')).to_have_count(2);page.locator('#playerList .mute-one:visible').click();expect(page.locator('#playerList .mute-one:visible')).to_have_attribute('aria-pressed','true');page.locator('#voiceAll').click();expect(page.locator('#voiceAll')).to_have_attribute('aria-pressed','true');page.screenshot(path='test-artifacts/social-players.png');page.locator('#playersDrawer [data-close-social]').click();page.locator('#openEmotes').click();expect(page.locator('#emoteGrid button')).to_have_count(12);page.locator('#emotesDrawer [data-close-social]').click();page.evaluate("mockSocket.emit({t:'scare',kind:'krampus'})");expect(page.locator('#krampus')).to_be_visible();page.screenshot(path='test-artifacts/social-krampus.png');expect(page.locator('#krampus')).to_be_hidden(timeout=5000)
    page.locator('#hostMode').select_option('custom');expect(page.locator('#playlist')).to_be_visible();page.locator('#playlist summary').click();page.locator('#playlistChoices input[value=tree]').uncheck();page.wait_for_function("!mockSocket.playlist.includes('tree')");page.locator('#playlist summary').click();page.locator('#lock').click();expect(page.locator('#lock')).to_have_text('Raum öffnen');page.locator('#lock').click();page.locator('#hostDuration').select_option('30');page.locator('#start').click()
    expect(page.locator('#phaseText')).to_contain_text('Runde 1',timeout=20000)
    page.locator('#pause').click();expect(page.locator('#pauseBanner')).to_be_visible();page.locator('#pause').click();expect(page.locator('#pauseBanner')).to_be_hidden();
    page.evaluate("mockSocket.phase='contest';mockSocket.game='quiz'");expect(page.locator('#challenge')).to_contain_text('Testfrage?');page.evaluate("mockSocket.game='race'");expect(page.locator('#challenge')).to_contain_text('Checkpoint 2');page.evaluate("mockSocket.game='hunt'");expect(page.locator('#challenge')).to_contain_text('Goldene Sterne');page.evaluate("mockSocket.phase='free';mockSocket.game='tree'");
    page.locator('[data-emote=wave]').click();page.wait_for_timeout(200);
    page.keyboard.down('KeyD');page.wait_for_timeout(500);page.keyboard.up('KeyD');page.wait_for_timeout(2500)
    page.wait_for_function("Array.from(document.querySelectorAll('.diagnostics')).some(e=>/\\d+ FPS.*\\d+ ms/.test(e.textContent))",timeout=15000)
    page.evaluate("mockSocket.phase='contest';mockSocket.game='tree';mockSocket.mx=0;mockSocket.mz=0");expect(page.locator('#challenge')).to_contain_text('Gold 35');page.wait_for_timeout(500);page.screenshot(path='test-artifacts/world-tree.png')
    page.evaluate("mockSocket.game='gifts';mockSocket.pos=34;mockSocket.z=-25;mockSocket.mx=0;mockSocket.mz=0");expect(page.locator('#challenge')).to_contain_text('Fließband');page.wait_for_timeout(1200);page.screenshot(path='test-artifacts/world-factory.png')
    page.evaluate("mockSocket.item='toy-blue';mockSocket.work=1.2");expect(page.locator('#item')).to_contain_text('Blau');expect(page.locator('#challenge')).to_contain_text('1.2 s');assert not errors,errors
    print('Isolated fallback UI PASS:',page.locator('.diagnostics').last.text_content())
    browser.close()
