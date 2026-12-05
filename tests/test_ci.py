"""rc.17 fix: the exact image is smoke-tested before the merge, only main and version tags publish,
and the browser start limit stays at 30 s, measured in the page itself."""
import re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / '.github/workflows/docker.yml').read_text(encoding='utf-8')
SMOKE = (ROOT / 'tests/browser_smoke.py').read_text(encoding='utf-8')


def job(name):
    return re.search(rf'^  {name}:\n(.*?)(?=^  \S|\Z)', WORKFLOW, re.M | re.S).group(1)


def step(body, name):
    return re.search(rf'^      - name: {re.escape(name)}\n(.*?)(?=^      - |\Z)', body, re.M | re.S).group(1)


class Workflow(unittest.TestCase):
    def test_image_smoke_runs_on_pull_requests(self):
        body = job('publish')
        self.assertIn('pull_request:', WORKFLOW)
        self.assertNotRegex(body.split('    steps:')[0], r'(?m)^    if:', 'the image job must not skip pull requests')
        smoke = step(body, 'Smoke test exact image and 100 WebSocket clients')
        for test in ['tests/load_test.py', 'tests/browser_smoke.py', 'tests/voice_browser.py']:
            self.assertIn('python ' + test, smoke)

    def test_only_main_and_version_tags_publish(self):
        body = job('publish')
        publish = step(body, 'Publish tested image')
        self.assertIn("if: github.event_name != 'pull_request' && (github.ref == 'refs/heads/main' || startsWith(github.ref, 'refs/tags/v'))", publish)
        self.assertIn('docker push', publish)
        rest = body.replace(publish, '')
        for command in ['docker push', 'docker login', 'GHCR_TOKEN']:
            self.assertNotIn(command, rest)
        self.assertNotIn('docker push', job('test'))


class SmokeStart(unittest.TestCase):
    def test_start_limit_measured_in_the_page(self):
        self.assertRegex(SMOKE, r'(?m)^STARTUP_LIMIT = 30$')
        self.assertIn('s.renderer=performance.now()', SMOKE)
        self.assertIn('ctx.add_init_script(START_PROBE)', SMOKE)
        self.assertIn("renderer_start(host, 'host'", SMOKE)
        self.assertIn("renderer_start(guest, 'guest'", SMOKE)
        self.assertIn("assert guest_mode == 'Babylon.js'", SMOKE)

    def test_opening_the_page_waits_as_long_as_the_renderer_check(self):
        # rc.18: the load event follows the renderer (game.js builds the scene while the module runs),
        # so Playwright's 30 s goto default was a second start limit measured outside the page; the
        # main run 47525284685 stopped the guest there. The limit stays the 30 s measured in the page.
        self.assertEqual(re.findall(r'\w+\.goto\([^\n]*', SMOKE), ["page.goto(url, wait_until='load', timeout=STARTUP_WAIT * 1000)"])
        self.assertIn("open_page(host, url, 'host', errors, notes)", SMOKE)
        self.assertIn("open_page(guest, host.url, 'guest', errors, notes)", SMOKE)
        self.assertRegex(SMOKE, r'(?m)^STARTUP_WAIT = 120$')
        self.assertIn('load event after', SMOKE)

    def test_host_controls_wait_for_the_server_like_every_other_round_trip(self):
        # rc.18: Playwright's 5 s default was too short for a server reply next to software WebGL.
        # The wait stays at the 20 s the other round trips use, below the 30 s start limit.
        self.assertRegex(SMOKE, r'(?m)^ROUNDTRIP = 20000$')
        for control in ['#playlist', '#lock', '#hostDuration', '#hostTeams', '#playerList .player-row']:
            checks = re.findall(rf"expect\(host\.locator\('{re.escape(control)}'\)\)[^\n]*", SMOKE)
            self.assertTrue(checks, control)
            for check in checks: self.assertIn('timeout=ROUNDTRIP)', check, control)
        self.assertIn("print(f'Host controls: playlist shown", SMOKE)

    def test_replies_and_frames_are_awaited_not_slept_for(self):
        # rc.18: emote, horn and punch, the mouse drag and click and the sideways walk poll until the
        # shared ROUNDTRIP deadline instead of sleeping a fixed time (5 s at most) and checking once,
        # like the server replies of the host controls.
        self.assertIn('deadline = time.monotonic() + ROUNDTRIP / 1000', SMOKE)
        self.assertNotRegex(SMOKE, r'for _ in range\(\d+\):')
        for what in ['Host emote or cosmetics not synchronized', "f'Missing {kind} sound event'",
                     'Dragging with the left button did not turn the camera',
                     'A click neither captured the mouse nor explained why', 'Host position did not change']:
            self.assertRegex(SMOKE, r'until\(host, [^\n]*' + re.escape(what), what)

    def test_the_krampus_cannot_knock_the_host_down_mid_check(self):
        # rc.18: the Krampus comes 70-130 s after the room opens and knocks down the elf it catches;
        # a knocked-down elf cannot emote or punch, so the one key press is lost. The slower rc.18
        # CI runs reached those checks in that window. Both pages use the players' own Krampus
        # switch from the start; the test checks that the switch shows it and the Krampus never
        # hunts the host.
        self.assertIn('ctx.add_init_script(KRAMPUS_OFF)', SMOKE)
        self.assertIn("localStorage.setItem('chaosScareOff','true')", SMOKE)
        self.assertIn("expect(host.locator('#scareOff')).to_be_checked()", SMOKE)
        self.assertIn("'The Krampus hunted the host although the host switched it off'", SMOKE)

    def test_every_wait_polls_with_a_timer(self):
        # Animation-frame polling stalls while software WebGL renders the first frames.
        self.assertEqual(len(re.findall(r'\.wait_for_function\(', SMOKE)), SMOKE.count('polling=POLL'))


if __name__ == '__main__':
    unittest.main()
