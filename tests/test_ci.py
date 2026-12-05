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

    def test_host_controls_wait_for_the_server_like_every_other_round_trip(self):
        # rc.18: Playwright's 5 s default was too short for a server reply next to software WebGL.
        # The wait stays at the 20 s the other round trips use, below the 30 s start limit.
        self.assertRegex(SMOKE, r'(?m)^ROUNDTRIP = 20000$')
        for control in ['#playlist', '#lock', '#hostDuration', '#hostTeams', '#playerList .player-row']:
            checks = re.findall(rf"expect\(host\.locator\('{re.escape(control)}'\)\)[^\n]*", SMOKE)
            self.assertTrue(checks, control)
            for check in checks: self.assertIn('timeout=ROUNDTRIP)', check, control)
        self.assertIn("print(f'Host controls: playlist shown", SMOKE)

    def test_every_wait_polls_with_a_timer(self):
        # Animation-frame polling stalls while software WebGL renders the first frames.
        self.assertEqual(len(re.findall(r'\.wait_for_function\(', SMOKE)), SMOKE.count('polling=POLL'))


if __name__ == '__main__':
    unittest.main()
