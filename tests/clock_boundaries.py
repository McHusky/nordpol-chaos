"""rc.9: run the whole unit suite at adversarial clock values.

time.monotonic() differs on every machine. For some values T, (T+d)-T is not exactly d
in floating point, so a test that probes a cooldown at exactly start+d passes on one
machine and fails on another. That broke the main CI run after the rc.9 merge twice
(emote, then party horn). This script pins server.now() to such values for every
duration the server uses and reports tests that fail only there.
"""
import io, pathlib, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import server

DURATIONS = sorted({.33, .35, .5, .6, .7, .8, .85, 1, 1.1, 1.2, 1.3, 2, 3, 4, 5, 10, 12, 20, 25, 45, 50, 90, 240, 300,
                    server.STALL_COOLDOWN, server.SFX_LIFETIME, server.EMOTE_SECONDS, server.EMOTE_COOLDOWN,
                    # rc.11 Nordwiese: Santa's gift and flight, race countdown and boost, tree toss.
                    server.SANTA_COOLDOWN, server.SANTA_LEAD, server.SANTA_FLIGHT_SECONDS, server.TRACK['countdown'],
                    server.TRACK['boostSeconds'], server.TOSS_MAX_HOLD, server.TOSS_MARKER_SECONDS,
                    # rc.12 award ceremony: the beats, the end of the podium freeze, rating cooldown.
                    *(at for _, at in server.CEREMONY_BEATS), server.CEREMONY_SECONDS, server.RATE_COOLDOWN,
                    # rc.13 Backstube & Werkstatt: bake deadlines and the timed jobs.
                    *(server.BAKERY[k] for k in ('pale', 'golden', 'burnt', 'cut', 'decorate')),
                    *(server.FACTORY[k] for k in ('repair', 'wrap')),
                    # rc.14 Schneeballkönig: a target stands, pops up again after a hit or folds away.
                    server.SNOWFIGHT['life'], server.SNOWFIGHT['respawn'], .4,
                    # rc.15 Eisbahn, Schatzkarte & Hürdenlauf: star chain window, comet respawn, the
                    # light beam over a chest, a new chest hiding, stumbling, a knocked hurdle, the
                    # bollard sound cooldown.
                    server.ICERINK['chain'], server.ICERINK['cometRespawn'], server.TREASURE['reveal'], 2,
                    server.HURDLES['stumble'], server.HURDLES['reset'], .25,
                    # rc.16 Quizshow & Schneeburg: a collapsed snow block rebuilds itself. The quiz
                    # slots and the speed bonus run on integer microseconds.
                    server.SNOWFORTS['rebuild']})
# rc.17 Rodelhang adds no new deadline: taking and returning a sled uses the interact cooldown (.33).


def traps(d, low, limit):
    # Clock values where (T+d)-T rounds below (low) or above d.
    found = []
    for i in range(400000):
        T = 20.0 + i * 0.0137
        r = (T + d) - T
        if (r < d) if low else (r > d):
            found.append(T)
            if len(found) >= limit: break
    return found


def run_suite(T):
    server.now = lambda: T
    suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests'))
    result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    return {t.id() for t, _ in result.failures + result.errors}, result.testsRun


def main(limit=2):
    original = server.now
    try:
        baseline, count = run_suite(1000.5)
        if baseline: raise SystemExit(f'Baseline failures at T=1000.5: {sorted(baseline)}')
        clocks = sorted({T for d in DURATIONS for low in (True, False) for T in traps(d, low, limit)})
        flaky = {}
        for T in clocks:
            failed, _ = run_suite(T)
            for name in failed: flaky.setdefault(name, []).append(round(T, 4))
    finally:
        server.now = original
    if flaky:
        for name, values in sorted(flaky.items()): print('FAIL', name, 'at clock values', values[:4])
        raise SystemExit(f'{len(flaky)} test(s) depend on the clock value')
    print(f'Clock boundaries PASS: {count} unit tests at {len(clocks)} adversarial clock values', flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
