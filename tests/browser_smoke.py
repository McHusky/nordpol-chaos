"""Run against the built image. By default require actual Babylon WebGL.
For source-only testing without npm, pass --allow-fallback.
"""
import argparse, gzip, json, time
from pathlib import Path
from playwright.sync_api import sync_playwright, expect, TimeoutError as PlaywrightTimeout

# The page itself must run a renderer within 30 s of navigation; the page measures this itself.
# Playwright only notices once the page's main thread is free again. With software WebGL in CI the
# first frames can hold it for a long time (the rc.17 publish run 47444105131 failed this way after
# 30 s), so the harness waits up to 120 s to read the time and polls with a timer, not per frame.
# The load event follows the renderer, because game.js builds the scene while the module runs. So
# opening the page waits as long: the rc.18 main run 47525284685 stopped the guest at Playwright's 30 s
# goto default, a second start limit measured outside the page.
STARTUP_LIMIT = 30
STARTUP_WAIT = 120
POLL = 250
# Everything that needs a server reply or the page's next frames waits as long as the other round
# trips (ms). Software WebGL in CI can hold the page for seconds: the rc.18 run 47516551712 stopped at
# the playlist after Playwright's 5 s default. The checks themselves are unchanged.
ROUNDTRIP = 20000
# The roaming Krampus arrives 70-130 s after the room opens and knocks down the elf it catches; a
# knocked-down elf cannot emote or punch, so a single key press is lost. The slower rc.18 CI runs reached
# those checks in that window (main run 47519960943 stopped at the emote). Both players switch the
# Krampus off with their own option before joining, as a returning player with that setting would.
KRAMPUS_OFF = "try{localStorage.setItem('chaosScareOff','true')}catch(e){}"
# Notes when the renderer attribute appears and the gaps of the following frames (diagnostics).
START_PROBE = """(()=>{const s=window.__nordpolStart={renderer:null,frames:[]};let last=0;
 new MutationObserver(()=>{if(s.renderer===null&&document.body&&document.body.dataset.renderer)s.renderer=performance.now();})
  .observe(document,{attributes:true,subtree:true,attributeFilter:['data-renderer']});
 const tick=()=>{const t=performance.now();if(last&&s.renderer!==null)s.frames.push(Math.round(t-last));last=t;if(s.frames.length<20)requestAnimationFrame(tick);};
 requestAnimationFrame(tick);})()"""


def startup_report(page, name, errors, notes):
    """After a failed start: load state, timings, errors and warnings in the log, plus a screenshot."""
    Path('test-artifacts').mkdir(exist_ok=True)
    try:
        info = page.wait_for_function("""() => JSON.stringify({ready: document.readyState, renderer: document.body?.dataset.renderer || null,
          now: Math.round(performance.now()), start: window.__nordpolStart, nav: performance.getEntriesByType('navigation')[0]})""",
          timeout=15000, polling=POLL).json_value()
    except Exception as e:  # the page may still be busy
        info = f'page busy: {e}'
    try: page.screenshot(path=f'test-artifacts/startup-{name}.png', timeout=15000)
    except Exception as e: info = f'{info} | screenshot failed: {e}'
    print(f'{name} startup diagnostics: {info} | errors {errors[-10:]} | console {notes[-15:]}', flush=True)


def open_page(page, url, name, errors, notes):
    """Open the page; its load event follows the renderer, so this waits as long as renderer_start."""
    try:
        page.goto(url, wait_until='load', timeout=STARTUP_WAIT * 1000)
    except PlaywrightTimeout:
        startup_report(page, name, errors, notes)
        raise


def renderer_start(page, name, since, errors, notes):
    """Wait for the renderer; return its mode, the start time in the page and when the harness saw it."""
    try:
        page.wait_for_function('document.body.dataset.renderer', timeout=STARTUP_WAIT * 1000, polling=POLL)
    except PlaywrightTimeout:
        startup_report(page, name, errors, notes)
        raise
    seen = time.monotonic() - since
    probe = page.evaluate('window.__nordpolStart') or {}
    at = (probe.get('renderer') or 0) / 1000
    load = (page.evaluate("performance.getEntriesByType('navigation')[0]?.loadEventStart") or 0) / 1000
    print(f'{name}: renderer after {at:.1f} s, load event after {load:.1f} s in the page, seen after {seen:.1f} s', flush=True)
    assert probe.get('renderer') is not None and at <= STARTUP_LIMIT, \
        f'{name}: renderer after {at:.1f} s in the page (limit {STARTUP_LIMIT} s), seen after {seen:.1f} s, frames {probe.get("frames")}'
    return page.locator('body').get_attribute('data-renderer'), at, seen


def main(url, fallback=False, executable=None):
    errors = []
    notes = []
    snapshots = []
    compressed = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=executable,
            args=['--no-sandbox', '--enable-webgl', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-proxy-server', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'])
        ctx = browser.new_context(viewport={'width': 1280, 'height': 800})
        ctx.add_init_script(START_PROBE)
        ctx.add_init_script(KRAMPUS_OFF)
        host = ctx.new_page()
        guest = ctx.new_page()
        for page in [host, guest]:
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'BJS' in m.text else None)
            page.on('console', lambda m: notes.append(f'{m.type}: {m.text}'[:300]) if m.type in ('error', 'warning') else None)
        def capture(payload):
            try:
                value = json.loads(gzip.decompress(payload) if isinstance(payload,bytes) else payload)
                if value.get('t') == 'state':
                    snapshots.append(value)
                    if isinstance(payload,bytes): compressed.append(True)
            except (TypeError, ValueError): pass
        host.on('websocket', lambda ws: ws.on('framereceived', capture))
        def until(page, check, what):
            # Polls a condition on captured snapshots or page state until ROUNDTRIP runs out.
            deadline = time.monotonic() + ROUNDTRIP / 1000
            while not check():
                assert time.monotonic() < deadline, what
                page.wait_for_timeout(100)
        opened = time.monotonic()
        open_page(host, url, 'host', errors, notes)
        mode, host_start, host_seen = renderer_start(host, 'host', opened, errors, notes)
        if not fallback:
            assert mode == 'Babylon.js', f'Expected Babylon, got {mode}'
            host.wait_for_function("""() => {
              const scene = BABYLON.EngineStore.LastCreatedScene;
              return scene && scene.getMeshByName('village')?.getTotalVertices()>1000 &&
                scene.getActiveMeshes().length>0 && scene.getMeshByName('roof-factory')?.getTotalVertices()>0 && scene.getMeshByName('roof-bakery')?.getTotalVertices()>0 && scene.getMeshByName('elf:coat:#d44e47')!==null && scene.getMeshByName('aurora')?.getTotalVertices()>0 &&
                ['festive-lights','moon-stars','detail-wood','detail-snow'].every(n=>scene.getMeshByName(n)?.getTotalVertices()>0);
            }""", timeout=45000, polling=POLL)
        host.locator('.quality').first.select_option('high')
        expect(host.locator('body')).to_have_attribute('data-quality', 'high')
        host.wait_for_timeout(500)
        host.locator('.quality').first.select_option('low')
        expect(host.locator('body')).to_have_attribute('data-quality', 'low')
        host.locator('#name').fill('Browser Host')
        expect(host.locator('.random-wardrobe')).to_contain_text('4.608')
        host.locator('#duration').select_option('240')
        host.locator('#create').click()
        expect(host.locator('#hud')).to_be_visible(timeout=20000)
        opened = time.monotonic()
        open_page(guest, host.url, 'guest', errors, notes)
        guest_mode, guest_start, guest_seen = renderer_start(guest, 'guest', opened, errors, notes)
        if not fallback:
            assert guest_mode == 'Babylon.js', f'Guest expected Babylon, got {guest_mode}'
        guest.locator('.quality').first.select_option('low')
        guest.locator('#name').fill('Browser Guest')
        guest.locator('#join').click()
        expect(guest.locator('#hud')).to_be_visible(timeout=20000)
        expect(host.locator('#population')).to_contain_text('2 / 100', timeout=20000)
        expect(host.locator('#hostDuration')).to_have_value('240', timeout=ROUNDTRIP)
        host.bring_to_front()
        host.wait_for_function("document.querySelector('#population').textContent.includes('2 / 100')", polling=POLL)
        # rc.10: both local fonts load, the key list folds away and remembers it, the emotes stay.
        host.wait_for_function('''['Fredoka','Nunito'].every(n=>[...document.fonts].some(f=>f.family.replace(/["']/g,'')===n&&f.status==='loaded'))''', timeout=20000, polling=POLL)
        expect(host.locator('#controlKeys')).to_be_visible()
        host.locator('#controlsToggle').click()
        expect(host.locator('#controlKeys')).to_be_hidden()
        expect(host.locator('#controlsToggle')).to_have_attribute('aria-expanded', 'false')
        expect(host.locator('#controls [data-emote=wave]')).to_be_visible()
        assert host.evaluate("localStorage.getItem('chaosControls')") == 'closed'
        host.locator('#controlsToggle').click()
        expect(host.locator('#controlKeys')).to_be_visible()
        assert host.evaluate("localStorage.getItem('chaosControls')") == 'open'
        if not fallback:
            # Halo and light-pool quads need texture coordinates, otherwise they render invisible.
            assert host.evaluate("(()=>{const s=BABYLON.EngineStore.LastCreatedScene;return ['halo','pool'].every(n=>s.getMeshByName(n)?.isVerticesDataPresent('uv'))&&s.getMeshByName('aurora').hasVertexAlpha&&s.imageProcessingConfiguration.toneMappingEnabled})()"), 'rc.10 lighting setup missing'
        if not fallback:
            # On "low", elves more than 19 m from the camera use the hatless far model by design.
            # Both elves spawn at random on the ring around the tree and the camera starts behind
            # the host, so the guest is out of that range in about 40 % of runs (up to ~25 m).
            # "medium" (32 m) always covers the ring, so the hat check no longer depends on luck.
            host.locator('#hud .quality').select_option('medium')
            expect(host.locator('body')).to_have_attribute('data-quality', 'medium')
            host.wait_for_function("BABYLON.EngineStore.LastCreatedScene.meshes.filter(m=>m.name.startsWith('elf:hat:')&&m.isVisible).reduce((n,m)=>n+m.thinInstanceCount,0)>=2", timeout=20000, polling=POLL)
            host.locator('#hud .quality').select_option('low')
            expect(host.locator('body')).to_have_attribute('data-quality', 'low')
        # Verify room chat and the individual/all mute controls in the actual UI.
        host.locator('#openChat').click();host.locator('#chatInput').fill('Hallo Nordpol!');host.locator('#chatForm button').click()
        guest.locator('#openChat').click();expect(guest.locator('#chatLog')).to_contain_text('Hallo Nordpol!',timeout=15000)
        guest.locator('#chatDrawer [data-close-social]').click();host.locator('#chatDrawer [data-close-social]').click()
        host.locator('#openPlayers').click();expect(host.locator('#playerList .player-row')).to_have_count(2, timeout=ROUNDTRIP)
        expect(host.locator('#scareOff')).to_be_checked()
        host.locator('#playerList .mute-one:visible').click();expect(host.locator('#playerList .mute-one:visible')).to_have_attribute('aria-pressed','true')
        host.locator('#voiceAll').click();expect(host.locator('#voiceAll')).to_have_attribute('aria-pressed','true');host.locator('#voiceAll').click();host.locator('#playersDrawer [data-close-social]').click()
        host.locator('#game').evaluate('(el)=>{el.tabIndex=0;el.focus();}')
        host.keyboard.press('Digit1')
        def seen_emote():
            return any(p[0]==s['host'] and p[13]=='wave' for s in snapshots for p in s['p'])
        until(host, seen_emote, 'Host emote or cosmetics not synchronized')
        # New actions travel through the real game WebSocket, not mock state.
        for key,kind in [('KeyJ','horn'),('KeyQ','punch')]:
            host.locator('#game').evaluate('(el)=>{el.tabIndex=0;el.focus();}')
            host.keyboard.press(key)
            until(host, lambda: any(e[1]==kind and e[4]==s['host'] for s in snapshots for e in s.get('sfx',[])), f'Missing {kind} sound event')
        if not fallback:
            host.wait_for_function("BABYLON.EngineStore.LastCreatedScene.getMeshByName('bouncepad')?.thinInstanceCount===4", polling=POLL)
        # rc.8: real mouse input reaches the game. Babylon's scene input used to cancel pointerdown,
        # which swallowed mousedown/mouseup: no click-to-capture, no click throw, no drag turn.
        host.evaluate("window.__mouse=[];for(const t of ['mousedown','mouseup'])window.addEventListener(t,e=>window.__mouse.push(t))")
        box = host.locator('#game').bounding_box(); cx, cy = box['x'] + box['width'] * .5, box['y'] + box['height'] * .42
        camera = None if fallback else "(()=>{const c=BABYLON.EngineStore.LastCreatedScene.activeCamera;return [c.position.x,c.position.z];})()"
        cam_before = host.evaluate(camera) if camera else None
        host.mouse.move(cx, cy); host.mouse.down(); host.mouse.move(cx + 160, cy, steps=10); host.mouse.up(); host.wait_for_timeout(300)
        until(host, lambda: len(host.evaluate('window.__mouse')) >= 2, 'No mouse events reached the page')
        assert host.evaluate('window.__mouse') == ['mousedown', 'mouseup'], host.evaluate('window.__mouse')
        if camera: until(host, lambda: host.evaluate(camera) != cam_before, 'Dragging with the left button did not turn the camera')
        host.mouse.click(cx, cy); host.wait_for_timeout(700)
        until(host, lambda: host.evaluate("document.pointerLockElement?.id==='game'") or host.locator('#toast').is_visible(), 'A click neither captured the mouse nor explained why')
        locked = host.evaluate("document.pointerLockElement?.id==='game'")
        if locked: host.evaluate('document.exitPointerLock()'); host.wait_for_timeout(300)
        print('Mouse PASS: drag turns camera, click', 'captures the mouse' if locked else 'shows the capture hint', flush=True)

        asked = time.monotonic(); host.locator('#hostMode').select_option('custom')
        expect(host.locator('#playlist')).to_be_visible(timeout=ROUNDTRIP); playlist_s = time.monotonic() - asked
        host.locator('#playlist summary').click()
        host.locator('#playlistChoices input[value=tree]').uncheck()
        host.wait_for_function("!document.querySelector('#playlistChoices input[value=tree]').checked", polling=POLL)
        host.locator('#playlist summary').click()
        host.locator('#hostMode').select_option('classic')
        host.locator('#lock').click()
        expect(host.locator('#lock')).to_have_text('Raum öffnen', timeout=ROUNDTRIP)
        host.locator('#lock').click()
        expect(host.locator('#lock')).to_have_text('Raum sperren', timeout=ROUNDTRIP)
        host.locator('#hostDuration').select_option('30')
        expect(host.locator('#hostDuration')).to_have_value('30', timeout=ROUNDTRIP)
        # rc.9: two players can play as two teams when the host asks for it.
        host.locator('#hostTeams').select_option('2')
        expect(host.locator('#hostTeams')).to_have_value('2', timeout=ROUNDTRIP)
        host.locator('#start').click()
        expect(host.locator('#phaseText')).to_contain_text('Runde 1', timeout=20000)
        expect(host.locator('#teamBar')).to_contain_text('TEAMS', timeout=20000)
        expect(guest.locator('#teamBar .team-row.mine')).to_have_count(1, timeout=20000)
        # Four-digit team totals must not push the compact team grid out of the scoreboard.
        assert host.evaluate("(()=>{const b=document.querySelector('#teamBar');b.querySelectorAll('.team-row b').forEach(x=>x.textContent='48.000');return b.scrollWidth<=b.clientWidth+1})()"), 'Team bar overflows the scoreboard'
        # rc.10: medal badges for the first two places of two players.
        expect(host.locator('#ranking .rank.r1')).to_have_count(1, timeout=20000)
        expect(host.locator('#ranking .rank.r2')).to_have_count(1)
        if not fallback:
            host.wait_for_function("BABYLON.EngineStore.LastCreatedScene.meshes.filter(m=>m.name.startsWith('team:')&&m.isVisible).reduce((n,m)=>n+m.thinInstanceCount,0)>=2", timeout=20000, polling=POLL)
        host.locator('#pause').click()
        expect(host.locator('#pauseBanner')).to_be_visible(timeout=20000)
        expect(guest.locator('#pauseBanner')).to_be_visible(timeout=20000)
        host.locator('#pause').click()
        expect(host.locator('#pauseBanner')).to_be_hidden(timeout=20000)
        host.wait_for_timeout(1200)
        assert snapshots, 'No WebSocket snapshots captured'
        if host.evaluate("typeof DecompressionStream==='function'"): assert compressed, 'No compressed snapshots'
        before = snapshots[-1]
        player_id = before['host']
        def pos(s): return next(p[3:5] for p in s['p'] if p[0] == player_id)
        # Sprint sideways around central tree; movement remains server-authoritative.
        # Hold the key at least 950 ms and until the server has moved the host.
        host.keyboard.down('KeyD'); host.wait_for_timeout(950)
        until(host, lambda: pos(before) != pos(snapshots[-1]), 'Host position did not change')
        host.keyboard.up('KeyD'); host.wait_for_timeout(650)
        host.keyboard.press('KeyF')
        host.wait_for_timeout(2800)
        host.wait_for_function("""() => Array.from(document.querySelectorAll('.diagnostics')).some(e=>/[1-9]\\d* FPS.*\\d+ ms/.test(e.textContent))""", timeout=20000, polling=POLL)
        expect(host.locator('#hostDuration')).to_have_value('30', timeout=ROUNDTRIP)
        # Check that actual actor instances are present in the Babylon scene.
        if not fallback:
            host.wait_for_function("BABYLON.EngineStore.LastCreatedScene.meshes.some(m=>m.name.startsWith('elf:')&&m.thinInstanceCount>0&&m.isVisible)", timeout=20000, polling=POLL)
        Path('test-artifacts').mkdir(exist_ok=True)
        host.screenshot(path='test-artifacts/browser-game.png')
        # The real build must render the new interactive items, not just load the menu.
        expect(host.locator('#challenge')).to_contain_text('Gold 35', timeout=45000)
        assert any(s.get('ornaments') and len(s['ornaments'])>=40 for s in snapshots), 'Missing ornament field'
        if not fallback:
            host.wait_for_function("BABYLON.EngineStore.LastCreatedScene.meshes.some(m=>m.name.startsWith('loot:')&&m.thinInstanceCount>0&&m.isVisible)",timeout=20000, polling=POLL)
        host.screenshot(path='test-artifacts/browser-tree.png')
        host.on('dialog', lambda d:d.accept())
        host.locator('#stop').click();expect(host.locator('#reset')).to_be_visible(timeout=20000);host.locator('#reset').click()
        expect(host.locator('#start')).to_be_visible(timeout=20000)
        host.locator('#hostMode').select_option('custom');host.locator('#playlist summary').click()
        for item in host.locator('#playlistChoices input').all():
            if item.get_attribute('value')!='gifts' and item.is_checked(): item.uncheck();host.wait_for_timeout(160)
        if not host.locator('#playlistChoices input[value=gifts]').is_checked(): host.locator('#playlistChoices input[value=gifts]').check()
        host.locator('#playlist summary').click();host.locator('#start').click()
        expect(host.locator('#challenge')).to_contain_text('Fließband',timeout=45000)
        assert any(s.get('belt') and s.get('game')=='gifts' for s in snapshots), 'Missing moving conveyor items'
        if not fallback:
            host.wait_for_function("BABYLON.EngineStore.LastCreatedScene.meshes.some(m=>m.name.startsWith('belt:')&&m.thinInstanceCount>0&&m.isVisible)",timeout=20000, polling=POLL)
        host.screenshot(path='test-artifacts/browser-factory.png')
        assert not any(isinstance(s.get('krampus'), list) and s['krampus'][7] == s['host'] for s in snapshots), \
            'The Krampus hunted the host although the host switched it off'
        assert not errors, errors
        print(f'Browser smoke PASS ({mode}): two clients, graphics options, 240/30 min, movement, FPS, ping')
        print(f'Startup: host renderer after {host_start:.1f} s in the page (seen after {host_seen:.1f} s), guest after {guest_start:.1f} s (seen after {guest_seen:.1f} s), limit {STARTUP_LIMIT} s')
        print(f'Host controls: playlist shown {playlist_s:.1f} s after choosing the own selection (round-trip wait {ROUNDTRIP // 1000} s)')
        print(host.locator('.diagnostics').last.text_content())
        browser.close()

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--url', default='http://127.0.0.1:8080')
    p.add_argument('--allow-fallback', action='store_true')
    p.add_argument('--executable')
    a = p.parse_args();main(a.url, a.allow_fallback, a.executable)
