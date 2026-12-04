"""rc.16 regression tests: the quiz show ("Quizshow": a speed bonus for quick right answers and an
estimate on the number line as the sixth question) and the snow forts ("Schneeburg") in the
snowball fight.

Every time is an explicit deadline relative to the match start, never now(): the clock boundary
harness pins server.now() to adversarial constants (tests/clock_boundaries.py). Interactions read
now(), so they run with it patched to the explicit time."""
import json, math, random, unittest
from pathlib import Path
from unittest.mock import patch
import server as s

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = json.loads((ROOT / 'public/world-layout.json').read_text(encoding='utf-8'))
QS, SF, BLOCKS = s.QUIZSHOW, s.SNOWFORTS, s.FORT_BLOCKS
SPAN = s.CONTEST_END_US - s.FREE_US
WINDOW = SPAN // s.QUIZ_SLOTS
UNTIL = int(WINDOW * QS['speedUntil'])
(X0, Z0), (X1, _) = QS['line']['from'], QS['line']['to']


class WS:
    closed = False


def at(r, us):
    """The time `us` microseconds after the start of the match."""
    return (r._started_us + us) / s.CLOCK_SCALE


def slot(i):
    """Microseconds into a round at which quiz question i appears."""
    return s.FREE_US - (-i * SPAN // s.QUIZ_SLOTS)


def room(n=2, game='quiz'):
    """A room 10 ms into the contest of `game` with n online players, all out of the way."""
    players = [s.Player(f'P{i}', None, WS()) for i in range(n)]
    r = s.Room('ABCDE', players[0], 30)
    for p in players[1:]:
        r.players[p.id] = p
    r.mode = 'custom'; r.playlist = [game]; r.start(30)
    r.update_phase(at(r, s.FREE_US + 10_000))
    assert (r.phase, r.game) == ('contest', game)
    for p in players:
        p.x, p.z = -40., -45.
    return r, players


def press(r, p, t):
    p.last_action = -1e9
    with patch.object(s, 'now', return_value=t):
        r.action(p, 'interact')


def estimate(r):
    return s.ESTIMATES[r.quiz_estimate]


class Numbers(unittest.TestCase):
    def test_numbers_come_from_the_world_layout(self):
        self.assertEqual(QS, LAYOUT['quizshow'])
        self.assertEqual(SF, LAYOUT['snowforts'])
        self.assertEqual((s.QUIZ_SLOTS, s.ESTIMATE_INDEX), (6, 5))

    def test_speed_bonus_steps_down_to_zero(self):
        top = QS['speed']
        self.assertEqual(s.speed_bonus(0, WINDOW), top)
        self.assertEqual(s.speed_bonus(-5, WINDOW), top, 'a lagging clock never adds points')
        self.assertEqual(s.speed_bonus(UNTIL // top - 1, WINDOW), top)
        self.assertEqual(s.speed_bonus(UNTIL // top + 1, WINDOW), top - 1)
        self.assertEqual(s.speed_bonus(UNTIL // 2, WINDOW), top // 2)
        self.assertEqual(s.speed_bonus(UNTIL - 1, WINDOW), 1)
        self.assertEqual(s.speed_bonus(UNTIL, WINDOW), 0)
        self.assertEqual(s.speed_bonus(WINDOW, WINDOW), 0)
        values = [s.speed_bonus(a, WINDOW) for a in range(0, WINDOW, WINDOW // 97)]
        self.assertEqual(values, sorted(values, reverse=True))

    def test_the_number_line_lies_behind_the_answer_fields(self):
        w = QS['line']['width']
        self.assertEqual(Z0, QS['line']['to'][1])
        for k in s.QUIZ_STATIONS:
            x, z, rad = s.STATIONS[k]
            self.assertTrue(X0 < x < X1)
            self.assertLess(z + rad, Z0 - w / 2, f'{k} and the line do not overlap')
        for x in (X0, (X0 + X1) / 2, X1):
            for z in (Z0 - w / 2, Z0, Z0 + w / 2):
                self.assertFalse(s.blocked(x, z, .45), (x, z))
                self.assertFalse(s.indoors(x, z))
        self.assertTrue(s.on_line(X0 - .5, Z0 + w / 2))
        self.assertFalse(s.on_line(X0 - .51, Z0))
        self.assertFalse(s.on_line(0, Z0 + w / 2 + .01))
        self.assertFalse(s.on_line(*s.STATIONS['answerB'][:2]))

    def test_estimate_value_snaps_to_the_step_and_clamps(self):
        self.assertEqual(s.estimate_value(X0, 0, 50, 1), 0)
        self.assertEqual(s.estimate_value(X1, 0, 50, 1), 50)
        self.assertEqual(s.estimate_value((X0 + X1) / 2, 0, 50, 1), 25)
        self.assertEqual(s.estimate_value(X0 - .4, 0, 50, 1), 0)
        self.assertEqual(s.estimate_value(X1 + .4, 0, 50, 1), 50)
        self.assertEqual(s.estimate_value(s.estimate_x(1444, 0, 3000), 0, 3000, 10), 1440)
        self.assertEqual(s.estimate_value(s.estimate_x(-7.4, -20, 20), -20, 20, 1), -7)
        self.assertEqual(s.estimate_value(s.estimate_x(363, 0, 600), 0, 600, 2), 364, 'halfway rounds up')

    def test_estimate_points(self):
        c = QS['estimate']
        self.assertEqual(s.estimate_points(15, 15, 0, 40), (c['points'] + c['bullseyeBonus'], True))
        self.assertEqual(s.estimate_points(16, 15, 0, 40), (23, False))
        self.assertEqual(s.estimate_points(25, 24, 0, 50), (23 + c['bullseyeBonus'], True), '2 % of the scale is a bullseye')
        self.assertEqual(s.estimate_points(14, 10, 0, 40), (15, False))
        self.assertEqual(s.estimate_points(20, 10, 0, 40), (0, False), 'a quarter of the scale away: nothing')
        self.assertEqual(s.estimate_points(0, 40, 0, 40), (0, False))
        self.assertEqual(s.estimate_points(1440, 1500, 0, 3000), (23 + c['bullseyeBonus'], True))
        self.assertEqual(s.estimate_points(1400, 1700, 0, 3000), (15, False))
        self.assertTrue(c['double'])

    def test_estimates_are_well_formed(self):
        self.assertGreaterEqual(len(s.ESTIMATES), 20)
        self.assertEqual(len({e[0] for e in s.ESTIMATES}), len(s.ESTIMATES), 'no question twice')
        for text, answer, lo, hi, step, unit in s.ESTIMATES:
            with self.subTest(text=text):
                self.assertTrue(text.endswith('?') and len(text) <= 110 and text[0].isupper())
                self.assertTrue(all(isinstance(v, int) for v in (answer, lo, hi, step)))
                self.assertLess(lo, answer); self.assertLess(answer, hi)
                self.assertEqual((answer - lo) % step, 0, 'the answer lies on the grid')
                self.assertEqual((hi - lo) % step, 0)
                self.assertEqual(s.estimate_value(s.estimate_x(answer, lo, hi), lo, hi, step), answer, 'reachable on the line')
                self.assertLessEqual((hi - lo) // step, 1000, 'at least 2.4 cm per step')
                self.assertIn(unit, ('', '°C'))

    def test_village_facts_come_from_the_game(self):
        by = {e[0]: e[1] for e in s.ESTIMATES}
        self.assertEqual(by['Wie viele Schneeblöcke haben die vier Schneeburgen zusammen?'], len(BLOCKS))
        self.assertEqual(by['Wie viele Disziplinen hat die Weihnachtsolympiade?'], len(s.GAMES))
        self.assertEqual(by['Wie viele Wichtel passen höchstens in einen Raum?'], s.MAX_PLAYERS)
        self.assertEqual(by['Wie viele Fragen hat der Quiz-Pool, ohne Schätzfragen?'], len(s.QUIZ))
        self.assertEqual(by['Wie viele Kometen gleiten höchstens gleichzeitig über das Eis?'], s.ICERINK['maxComets'])
        self.assertEqual(by['Wie viele goldene Glöckchen hängen im Nordpol-Dorf?'], len(s.BELLS))
        self.assertEqual(by['Wie viele Minuten hat der Heiligabend?'], 24 * 60)
        self.assertEqual(by['Wie viele Geschenke gibt es im Lied „The Twelve Days of Christmas“ insgesamt?'], sum(n * (13 - n) for n in range(1, 13)))

    def test_german_numbers(self):
        self.assertEqual(s.german_number(4608), '4.608')
        self.assertEqual(s.german_number(-7), '-7')
        self.assertEqual(s.german_number(1.5), '1,5')

    def test_block_height(self):
        self.assertEqual(s.block_height(SF['hp']), SF['height'])
        self.assertEqual(s.block_height(0), 0)
        heights = [s.block_height(hp) for hp in range(1, SF['hp'] + 1)]
        self.assertEqual(heights, sorted(heights))
        self.assertGreater(heights[0], .4, 'a damaged block still stops low balls')

    def test_four_forts_of_five_blocks_facing_the_tree(self):
        self.assertEqual(len(BLOCKS), 20)
        self.assertEqual(sorted({b[3] for b in BLOCKS}), [0, 1, 2, 3])
        lim = SF['radius'] + .45
        for fort in range(4):
            wall = [b for b in BLOCKS if b[3] == fort]
            self.assertEqual(len(wall), 5)
            for (x, z, *_), (x2, z2, *_) in zip(wall, wall[1:]):
                self.assertLess(math.hypot(x - x2, z - z2), 2 * lim, 'no elf squeezes through a seam')
            cx, cz = sum(b[0] for b in wall) / 5, sum(b[1] for b in wall) / 5
            self.assertTrue(10 < math.hypot(cx, cz) < 25)
        for x, z, yaw, _ in BLOCKS:
            with self.subTest(block=(x, z)):
                self.assertTrue(math.isfinite(yaw))
                self.assertFalse(s.blocked(x, z, SF['radius']), 'clear of buildings and props')
                self.assertFalse(s.indoors(x, z))
                for k, (sx, sz, rad, *_) in s.STATIONS.items():
                    self.assertGreater(math.hypot(x - sx, z - sz), rad + SF['radius'], k)
                self.assertGreater(abs(z - Z0), QS['line']['width'] / 2 + SF['radius'], 'off the number line')
                lo, hi = s.SNOWFIGHT['ring']
                self.assertTrue(lo < math.hypot(x, z) < hi, 'inside the snowball ring')

    def test_fort_push(self):
        full = [SF['hp']] * len(BLOCKS); lim = SF['radius'] + .45
        bx, bz, *_ = BLOCKS[2]; d = math.hypot(bx, bz); ux, uz = bx / d, bz / d
        inside = (bx - ux * .2, bz - uz * .2)  # 20 cm into block 2 from the tree side, clear of its neighbours
        x, z = s.fort_push(*inside, full)
        self.assertAlmostEqual(math.hypot(x - bx, z - bz), lim)
        self.assertAlmostEqual(math.atan2(x - bx, z - bz), math.atan2(-ux, -uz), msg='straight back out')
        self.assertEqual(s.fort_push(*inside, full, y=SF['height']), inside, 'jumping over a full block')
        self.assertNotEqual(s.fort_push(*inside, full, y=s.block_height(2) + .01), inside, 'not high enough')
        low = list(full); low[2] = 2
        self.assertEqual(s.fort_push(*inside, low, y=s.block_height(2) + .01), inside, 'over a damaged block')
        low[2] = 0
        self.assertEqual(s.fort_push(*inside, low), inside, 'a heap does not block')
        x, z = s.fort_push(bx, bz, full)
        self.assertLess(math.hypot(x, z), d, 'dead centre: out towards the tree')
        (ax, az, *_), (cx, cz, *_) = BLOCKS[0], BLOCKS[1]
        x, z = s.fort_push((ax + cx) / 2, (az + cz) / 2, full)
        for i, (qx, qz, *_) in enumerate(BLOCKS):
            self.assertGreaterEqual(math.hypot(x - qx, z - qz), lim - 1e-6, i)
        self.assertEqual(s.fort_push(0., 0., full), (0., 0.))

    def test_nobody_walks_through_a_wall(self):
        # Elves walk straight at every block and every seam from both sides in 5 cm steps (one
        # tick at sprint speed is about 40 cm, so this is finer than the game). They stop at the wall.
        full = [SF['hp']] * len(BLOCKS); lim = SF['radius'] + .45
        aims = [b[:2] for b in BLOCKS] + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(BLOCKS, BLOCKS[1:]) if a[3] == b[3]]
        for ax, az in aims:
            d = math.hypot(ax, az); ux, uz = ax / d, az / d
            for sign in (1, -1):
                with self.subTest(aim=(ax, az), sign=sign):
                    x, z = ax - sign * ux * 3, az - sign * uz * 3
                    for _ in range(120):
                        x, z = s.fort_push(x + sign * ux * .05, z + sign * uz * .05, full)
                        self.assertTrue(all(math.hypot(x - bx, z - bz) >= lim - 1e-6 for bx, bz, *_ in BLOCKS))
                    self.assertLess(sign * ((x - ax) * ux + (z - az) * uz), 0, 'still on its own side')

    def test_new_awards(self):
        self.assertEqual(len(s.AWARDS), 31)  # rc.17 adds sledspeed (tests/test_rc17.py)
        rows = {row[0]: row for row in s.AWARDS}
        self.assertEqual(rows['forts'], ('forts', '🏰', 'Burgbaumeister', 'max', '{} Schneeblock', '{} Schneeblöcke'))
        self.assertEqual(rows['speedy'][1:4], ('⚡', 'Blitzmerker', 'max'))
        self.assertEqual(rows['bullseyes'][1:4], ('📏', 'Schätzkönig', 'max'))
        r, (a, b) = room(2, 'quiz')
        a.stats = {'forts': 1, 'speedy': 17}; b.stats = {'forts': 4, 'bullseyes': 1, 'speedy': 9}
        by = {row[1]: row for row in r.compute_awards()}
        self.assertEqual(by['Burgbaumeister'][2:], [['P1'], '4 Schneeblöcke'])
        self.assertEqual(by['Blitzmerker'][2:], [['P0'], '17 Tempo-Punkte'])
        self.assertEqual(by['Schätzkönig'][2:], [['P1'], '1 Volltreffer'])


class QuizShow(unittest.TestCase):
    def setUp(self):
        random.seed(16)
        self.r, self.ps = room(3, 'quiz')

    def answer(self, p, us, right=True):
        """p walks onto an answer field `us` microseconds into the round and presses E."""
        r = self.r; t = at(r, us); r.update_phase(t)
        c = r.quiz_correct(r.quiz_order[r.quiz_index])
        p.x, p.z = s.STATIONS[s.QUIZ_STATIONS[c if right else (c + 1) % 3]][:2]
        press(r, p, t)
        p.x, p.z = -40., -45.
        return t

    def test_six_question_slots(self):
        r = self.r
        self.assertEqual((r.quiz_index, len(r.quiz_order)), (0, 5))
        for i in range(1, s.QUIZ_SLOTS):
            r.update_phase(at(r, slot(i) - 1)); self.assertEqual(r.quiz_index, i - 1)
            r.update_phase(at(r, slot(i))); self.assertEqual(r.quiz_index, i)
            self.assertEqual(r.quiz_age_us(at(r, slot(i))), 0)
        r.update_phase(at(r, s.CONTEST_END_US - 1))
        self.assertEqual((r.phase, r.quiz_index), ('contest', s.ESTIMATE_INDEX))
        self.assertGreaterEqual(s.CONTEST_END_US - slot(s.ESTIMATE_INDEX), WINDOW, 'the estimate gets a full slot')

    def test_quick_right_answer_gets_the_full_bonus(self):
        a = self.ps[0]
        self.answer(a, slot(0) + 10_000)
        self.assertEqual(a.raw, QS['points'] + QS['speed'])
        self.assertEqual((a.stats['quiz'], a.stats['speedy']), (1, QS['speed']))

    def test_the_bonus_fades_and_ends(self):
        a, b, c = self.ps
        self.answer(a, slot(1) + UNTIL // 2)
        self.answer(b, slot(1) + UNTIL - 1)
        self.answer(c, slot(1) + UNTIL)
        self.assertEqual((a.raw, b.raw, c.raw), (QS['points'] + QS['speed'] // 2, QS['points'] + 1, QS['points']))
        self.assertEqual((a.stats['speedy'], b.stats['speedy'], c.stats.get('speedy')), (QS['speed'] // 2, 1, None))

    def test_a_wrong_answer_scores_nothing_and_stays(self):
        a = self.ps[0]
        t = self.answer(a, slot(2) + 1000, right=False)
        self.assertEqual((a.raw, a.answered), (0, 2))
        c = self.r.quiz_correct(self.r.quiz_order[2])
        a.x, a.z = s.STATIONS[s.QUIZ_STATIONS[c]][:2]; press(self.r, a, t + 1)
        self.assertEqual(a.raw, 0, 'one answer per question')

    def test_the_final_stretch_falls_into_the_estimate(self):
        # The multiple-choice questions end before the stretch; the estimate always counts double,
        # whether the stretch is on or not (gain(..., double=True)), never four times.
        self.assertLessEqual(slot(s.ESTIMATE_INDEX), s.CONTEST_END_US - s.STRETCH_US)
        r = self.r; a = self.ps[0]; r.stretch = True
        r.gain(a, 7, QS['estimate']['double'])
        self.assertEqual(a.raw, 14)

    def test_without_a_clock_there_is_no_bonus(self):
        r = self.r; r._started_us = None
        self.assertIsNone(r.quiz_age_us(0.))
        self.assertEqual(r.quiz_bonus(0.), 0)

    def test_snapshot_shows_age_and_window(self):
        r = self.r; t = at(r, slot(1) + 2_500_000); r.update_phase(t)
        q = r.snapshot(t)['quiz']
        self.assertEqual((q['index'], q['age'], q['window']), (1, 2.5, round(WINDOW / s.CLOCK_SCALE, 2)))
        self.assertEqual(len(q['answers']), 3)
        self.assertNotIn('estimate', q)

    def go_to_estimate(self):
        r = self.r; t = at(r, slot(s.ESTIMATE_INDEX) + 1000); r.update_phase(t)
        self.assertEqual(r.quiz_index, s.ESTIMATE_INDEX)
        return t

    def test_the_estimate_question_in_the_snapshot(self):
        t = self.go_to_estimate(); text, _, lo, hi, step, unit = estimate(self.r)
        d = self.r.snapshot(t)
        self.assertEqual(d['quiz'], {'index': 5, 'text': text, 'answers': [], 'estimate': [lo, hi, step, unit]})
        self.assertEqual(d['quizReveal']['index'], 4, 'the last multiple-choice answer is still shown')
        json.dumps(d)

    def test_locking_a_guess_needs_the_line_and_counts_once(self):
        r = self.r; a = self.ps[0]; t = self.go_to_estimate(); _, answer, lo, hi, step, _ = estimate(r)
        a.x, a.z = s.STATIONS['answerB'][:2]; press(r, a, t)
        self.assertEqual(a.answered, -1, 'the answer fields do nothing now')
        a.x, a.z = s.estimate_x(answer, lo, hi) + .3, Z0 + .5; press(r, a, t + .5)
        self.assertEqual((a.answered, a.answer), (s.ESTIMATE_INDEX, s.estimate_value(a.x, lo, hi, step)))
        self.assertEqual([e[1] for e in r.sfx if e[1] == 'lockin'], ['lockin'])
        first = a.answer; a.x = X1; press(r, a, t + 1)
        self.assertEqual(a.answer, first, 'one guess per player')
        self.assertEqual(a.raw, 0, 'scored only after the whistle')
        self.assertEqual(r.progress_data(t + 1)[a.id][1:], [s.ESTIMATE_INDEX, first])

    def lock(self, p, guess):
        r = self.r; _, _, lo, hi, step, _ = estimate(r)
        p.x, p.z = s.estimate_x(guess, lo, hi), Z0
        self.assertTrue(r.lock_estimate(p, at(r, slot(s.ESTIMATE_INDEX) + 2000)))
        self.assertEqual(p.answer, guess)

    def test_results_score_the_estimate_doubled_and_name_the_closest(self):
        r = self.r; a, b, c = self.ps; t = self.go_to_estimate(); _, answer, lo, hi, step, unit = estimate(r)
        off = next(v for v in range(answer + step, hi + 1, step) if not s.estimate_points(v, answer, lo, hi)[1])
        self.lock(a, answer); self.lock(b, off)
        pa, _ = s.estimate_points(answer, answer, lo, hi); pb, _ = s.estimate_points(off, answer, lo, hi)
        end = at(r, s.CONTEST_END_US)
        r.update_phase(end)
        self.assertEqual(r.phase, 'results')
        self.assertEqual((a.raw, b.raw, c.raw), (2 * pa, 2 * pb, 0))
        self.assertEqual((a.stats.get('bullseyes'), b.stats.get('bullseyes')), (1, None))
        self.assertEqual(r.estimate_result, {'answer': answer, 'best': [['P0', answer], ['P1', off]]})
        self.assertEqual(r.history[-1]['results'][0][:2], ['P0', 2 * pa], 'counted before the round was ranked')
        u = ' ' + unit if unit else ''
        self.assertIn(f'📏 Schätzfrage: {s.german_number(answer)}{u} · am nächsten: P0 ({s.german_number(answer)}{u})', r.events)
        self.assertTrue(any(e[1] == 'bell' for e in r.sfx))
        rv = r.snapshot(end)['quizReveal']
        self.assertEqual(rv, {'index': 5, 'estimate': [lo, hi, step, unit], 'answer': answer, 'best': [['P0', answer], ['P1', off]]})
        r.resolve_estimate(end + 1)
        self.assertEqual(a.raw, 2 * pa, 'scored once')

    def test_nobody_guessed(self):
        r = self.r; self.go_to_estimate()
        r.update_phase(at(r, s.CONTEST_END_US))
        self.assertEqual(r.estimate_result['best'], [])
        self.assertTrue(all(p.raw == 0 for p in self.ps))

    def test_a_skipped_results_phase_still_scores_the_estimate(self):
        r = self.r; a = self.ps[0]; self.go_to_estimate(); _, answer, *_ = estimate(r)
        self.lock(a, answer)
        r.update_phase(at(r, s.ROUND_US + s.FREE_US // 2))
        self.assertEqual((r.round, r.phase), (1, 'free'))
        self.assertEqual(r.history[-1]['results'][0][:2], ['P0', 2 * (QS['estimate']['points'] + QS['estimate']['bullseyeBonus'])])
        self.assertEqual((r.quiz_estimate, r.estimate_result, r.estimate_done), (None, None, False))

    def test_stopping_the_party_scores_the_estimate(self):
        r = self.r; a = self.ps[0]; t = self.go_to_estimate(); _, answer, *_ = estimate(r)
        self.lock(a, answer)
        r.stop(t + 1)
        self.assertEqual(r.phase, 'final')
        self.assertEqual(r.history[-1]['results'][0][:2], ['P0', 2 * (QS['estimate']['points'] + QS['estimate']['bullseyeBonus'])])

    def test_estimates_do_not_repeat_until_the_pool_is_used(self):
        r = self.r; r.estimate_seen = set(); seen = []
        for _ in range(len(s.ESTIMATES)):
            r.pick_quiz(); seen.append(r.quiz_estimate)
        self.assertEqual(sorted(seen), list(range(len(s.ESTIMATES))))
        r.pick_quiz()
        self.assertEqual(r.estimate_seen, {r.quiz_estimate}, 'then the pool refills')

    def test_reset_clears_the_estimate(self):
        r = self.r; self.go_to_estimate(); self.lock(self.ps[0], estimate(r)[1])
        r.reset()
        self.assertEqual((r.quiz_estimate, r.estimate_seen, r.estimate_done, r.estimate_result), (None, set(), False, None))


class Forts(unittest.TestCase):
    def setUp(self):
        random.seed(17)
        self.r, self.ps = room(3, 'snowballs')
        self.t0 = at(self.r, s.FREE_US + 10_000)

    def ball(self, i, y, dist=1., owner=None):
        """A snowball `dist` metres before block i, flying straight at it at height y."""
        bx, bz, *_ = BLOCKS[i]; ux, uz = bx / math.hypot(bx, bz), bz / math.hypot(bx, bz)
        self.r.shots += 1
        s_ = [self.r.shots, (owner or self.ps[0]).id, bx - ux * dist, bz - uz * dist, y, ux * 21, uz * 21, 2.1, 'snowball', 0]
        self.r.projectiles.append(s_)
        return s_

    def test_forts_stand_fresh_in_every_contest(self):
        r = self.r
        self.assertEqual(r.fort_hp, [SF['hp']] * len(BLOCKS))
        self.assertEqual(r.snapshot(self.t0)['forts'], [])

    def test_a_low_ball_hits_the_block(self):
        r = self.r; t = self.t0 + 1
        self.ball(3, .8); r.tick(t, .05)
        self.assertEqual((r.fort_hp[3], r.projectiles), (SF['hp'] - 1, []))
        self.assertEqual([e[1] for e in r.sfx if e[1] in ('snowhit', 'crumble')], ['snowhit'])
        self.assertEqual(r.snapshot(t)['forts'], [[3, SF['hp'] - 1, -1]])

    def test_a_high_ball_flies_over(self):
        r = self.r; t = self.t0 + 1
        shot = self.ball(3, SF['height'] + .1); r.tick(t, .05)
        self.assertEqual(r.fort_hp[3], SF['hp'])
        self.assertIn(shot, r.projectiles)
        r.projectiles = []; r.fort_hp[3] = 1
        shot = self.ball(3, s.block_height(1) + .1); r.tick(t + .1, .05)
        self.assertEqual(r.fort_hp[3], 1, 'over a low, damaged block')

    def test_four_hits_collapse_and_it_rebuilds_itself(self):
        r = self.r; t = self.t0 + 1
        for k in range(SF['hp']):
            self.ball(7, .5); r.tick(t + k * .1, .05)
        down = t + (SF['hp'] - 1) * .1
        self.assertEqual((r.fort_hp[7], r.fort_down), (0, {7: down}))
        self.assertEqual(sum(e[1] == 'crumble' for e in r.sfx), 1)
        self.assertEqual(r.snapshot(down + 2)['forts'], [[7, 0, 2.0]])
        shot = self.ball(7, .3); r.tick(down + 1, .05)
        self.assertIn(shot, r.projectiles, 'balls fly over the heap')
        r.projectiles = []
        r.tick(down + SF['rebuild'] - .01, .05)
        self.assertEqual(r.fort_hp[7], 0)
        r.tick(down + SF['rebuild'], .05)
        self.assertEqual((r.fort_hp[7], r.fort_down), (SF['hp'], {}))
        self.assertTrue(any(e[1] == 'snowstack' for e in r.sfx))

    def test_hits_on_blocks_score_nothing(self):
        r = self.r; t = self.t0 + 1
        for k in range(SF['hp']):
            self.ball(0, .5); r.tick(t + k * .1, .05)
        self.assertTrue(all(p.raw == 0 for p in self.ps))

    def near(self, p, i, d):
        bx, bz, *_ = BLOCKS[i]; ux, uz = bx / math.hypot(bx, bz), bz / math.hypot(bx, bz)
        p.x, p.z = bx - ux * d, bz - uz * d

    def test_rebuilding_a_heap_with_e_scores(self):
        r = self.r; a = self.ps[0]; t = self.t0 + 1
        r.fort_hp[4] = 0; r.fort_down = {4: t}
        self.near(a, 4, SF['reach'] + .01); press(r, a, t + .1)
        self.assertEqual(r.fort_hp[4], 0, 'out of reach')
        self.near(a, 4, SF['reach'] - .01); press(r, a, t + .2)
        self.assertEqual((r.fort_hp[4], r.fort_down, a.raw, a.stats['forts']), (SF['hp'], {}, SF['build'], 1))
        self.assertTrue(any(e[1] == 'snowstack' for e in r.sfx))

    def test_patching_a_damaged_block_is_free(self):
        r = self.r; a = self.ps[0]; t = self.t0 + 1
        r.fort_hp[4] = 2
        self.near(a, 4, 1.2); press(r, a, t)
        self.assertEqual((r.fort_hp[4], a.raw, a.stats.get('forts')), (SF['hp'], 0, None))
        press(r, a, t + 1)
        self.assertEqual(a.raw, 0, 'nothing to do at a full block')

    def test_e_picks_the_nearest_damaged_block(self):
        r = self.r; a = self.ps[0]; t = self.t0 + 1
        r.fort_hp[10] = r.fort_hp[11] = 0; r.fort_down = {10: t, 11: t}
        self.near(a, 11, .9); press(r, a, t + .1)
        self.assertEqual((r.fort_hp[10], r.fort_hp[11]), (0, SF['hp']))

    def test_walkers_are_pushed_out_jumpers_pass(self):
        r = self.r; a = self.ps[0]; t = self.t0 + 1
        bx, bz, *_ = BLOCKS[15]; lim = SF['radius'] + .45
        a.x, a.z, a.y, a.mx, a.mz, a.last_input = bx + .3, bz, 0., 0., 0., t
        r.tick(t, .05)
        self.assertGreaterEqual(math.hypot(a.x - bx, a.z - bz), lim - 1e-9)
        a.x, a.z, a.y, a.vy = bx + .3, bz, SF['height'] + .2, 0.
        r.tick(t + .05, .05)
        self.assertLess(math.hypot(a.x - bx, a.z - bz), lim, 'jumping over')

    def test_forts_only_in_the_snowball_contest(self):
        r, (a, _) = room(2, 'race')
        bx, bz, *_ = BLOCKS[15]; t = at(r, s.FREE_US + 1_000_000)
        a.x, a.z, a.mx, a.mz, a.last_input = bx + .3, bz, 0., 0., t
        r.tick(t, .05)
        self.assertEqual((a.x, a.z), (bx + .3, bz))
        self.assertEqual(r.snapshot(t)['forts'], [])

    def test_targets_keep_clear_of_the_forts(self):
        r = self.r; lim = SF['radius'] + 1.2
        for k in range(300):
            q = r.new_target(self.t0)
            for bx, bz, *_ in BLOCKS:
                self.assertGreaterEqual(math.hypot(q[1] - bx, q[2] - bz), lim - .01, (k, q))

    def test_a_pause_keeps_the_rebuild_time(self):
        r = self.r; t = self.t0 + 1
        r.fort_hp[9] = 0; r.fort_down = {9: t}
        r.pause(t + 1); r.resume(t + 11)
        self.assertAlmostEqual(r.fort_down[9], t + 10, places=5)

    def test_results_and_the_next_round_restore_the_forts(self):
        r = self.r; t = self.t0 + 1
        r.fort_hp[1] = 0; r.fort_down = {1: t}; r.fort_hp[2] = 3
        end = at(r, s.CONTEST_END_US)
        r.update_phase(end)
        self.assertEqual((r.phase, r.fort_hp, r.fort_down), ('results', [SF['hp']] * len(BLOCKS), {}))
        self.assertEqual(r.snapshot(end)['forts'], [])
        r.fort_hp[1] = 0
        r.update_phase(at(r, s.ROUND_US + 1000))
        self.assertEqual(r.fort_hp, [SF['hp']] * len(BLOCKS))

    def test_stop_and_reset_restore_the_forts(self):
        r = self.r; t = self.t0 + 1
        r.fort_hp[5] = 0; r.fort_down = {5: t}
        r.stop(t + 1)
        self.assertEqual((r.fort_hp[5], r.fort_down), (SF['hp'], {}))
        r.fort_hp[5] = 1; r.reset()
        self.assertEqual(r.fort_hp[5], SF['hp'])


if __name__ == '__main__':
    unittest.main()
