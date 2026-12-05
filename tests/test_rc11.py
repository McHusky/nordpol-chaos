"""rc.11 regression tests: Nordwiese (reindeer sleigh race, tree toss) and Santa.

Every time is an explicit deadline relative to the room start, never now(): the clock
boundary harness pins server.now() to adversarial constants (tests/clock_boundaries.py)."""
import math, unittest
import server as s


class WS:
    closed = False


def room(n=3, games=None):
    players = [s.Player(f'P{i}', None, WS()) for i in range(n)]
    r = s.Room('ABCDE', players[0], 30)
    for p in players[1:]:
        r.players[p.id] = p
    if games:
        r.mode = 'custom'; r.playlist = list(games)
    return r, players


def contest(games, n=3):
    """A started room in the contest phase of its first round. Returns room, players, t."""
    r, ps = room(n, games)
    r.start(30)
    t = r.started + s.FREE_US / s.CLOCK_SCALE + .01
    r.update_phase(t)
    return r, ps, t


def steer(p, x, z, run=True, t=0.):
    d = math.hypot(x, z) or 1
    p.mx, p.mz, p.run, p.last_input = x / d, z / d, run, t


class Schedule(unittest.TestCase):
    def test_new_disciplines_in_the_classic_party(self):
        self.assertEqual(len(s.GAMES), 11)
        self.assertEqual(s.GAMES[:6], ['tree', 'sleigh', 'gifts', 'snowballs', 'treetoss', 'cookies'])
        r, _ = room()
        r.start(30)
        self.assertEqual(r.schedule, s.GAMES[:6])

    def test_every_discipline_from_one_hour_and_all_durations_kept(self):
        self.assertEqual(sorted(s.DURATIONS), [30, 60, 120, 240])
        for mode in ('classic', 'random'):
            for d in (60, 120, 240):
                r, _ = room()
                r.mode = mode
                r.start(d)
                self.assertEqual(len(r.schedule), d // 5)
                self.assertEqual(set(r.schedule), set(s.GAMES), (mode, d))
                self.assertFalse(any(a == b for a, b in zip(r.schedule, r.schedule[1:])), (mode, d))


class Track(unittest.TestCase):
    def test_reference_points_shared_with_the_browser(self):
        # tests/nordwiese.test.js checks the same numbers against public/nordwiese.js.
        self.assertAlmostEqual(s.TRACK_LENGTH, 4 * 34 + 2 * math.pi * 21)
        for k, (x, z) in {0: (10, 64.5), 4: (52.664, 95.126), 8: (-10, 106.5), 12: (-52.664, 75.874)}.items():
            px, pz, *_ = s.track_point(s.gate_s(k))
            self.assertAlmostEqual(px, x, places=3); self.assertAlmostEqual(pz, z, places=3)
        self.assertEqual([round(v, 3) for v in s.grid_slot(0)], [7.8, 59.1])
        self.assertEqual([round(v, 3) for v in s.grid_slot(97)], [-26.0, 69.9])
        self.assertEqual([[round(v, 3) for v in b] for b in s.BOOST_PADS], [[-18.0, 61.9], [-6.0, 67.1], [17.973, 103.9], [5.973, 109.1]])

    def test_track_coordinates_round_trip(self):
        for i in range(400):
            sc = i * s.TRACK_LENGTH / 400 + .123
            for d in (-6.4, -3, 0, 2.5, 6.4):
                x, z = s.track_offset(sc, d)
                back, side = s.track_coords(x, z)
                self.assertAlmostEqual((back - sc + s.TRACK_LENGTH / 2) % s.TRACK_LENGTH - s.TRACK_LENGTH / 2, 0, places=6)
                self.assertAlmostEqual(side, d, places=6)
                self.assertTrue(s.on_track(x, z))
        self.assertFalse(s.on_track(0, 85.5))  # infield
        self.assertFalse(s.on_track(0, 50))  # village side

    def test_nothing_solid_on_the_track_and_it_is_inside_the_fence(self):
        b = s.BOUNDS
        for i in range(540):
            for d in (-6.5, -4, -2, 0, 2, 4, 6.5):
                x, z = s.track_offset(i / 2, d)
                self.assertFalse(s.blocked(x, z), (i / 2, d))
                self.assertTrue(b[0] + 1 < x < b[1] - 1 and b[2] < z < b[3] - 1)
        # The village path leads straight onto the start straight.
        self.assertTrue(s.clear_line(0, 8, 0, 62, .45))

    def test_start_grid_fits_a_full_room(self):
        slots = [s.grid_slot(i) for i in range(100)]
        self.assertEqual(len({(round(x, 2), round(z, 2)) for x, z in slots[:98]}), 98)
        for x, z in slots:
            self.assertTrue(s.on_track(x, z)); self.assertFalse(s.blocked(x, z))
            sc, _ = s.track_coords(x, z)
            self.assertLess(sc, s.TRACK['finish'])  # behind the start line

    def test_gate_window(self):
        for k in range(s.GATES_PER_LAP):
            x, z, tx, tz = s.track_point(s.gate_s(k))
            self.assertTrue(s.gate_hit(k, x, z))
            self.assertTrue(s.gate_hit(k, x - tz * 6, z + tx * 6))  # whole width
            self.assertFalse(s.gate_hit(k, x - tx * 4, z - tz * 4))  # not yet there
            self.assertFalse(s.gate_hit(k, x - tz * 12, z + tx * 12))  # infield shortcut


class SleighRace(unittest.TestCase):
    def test_line_up_and_countdown(self):
        r, ps, t = contest(['sleigh'], 4)
        self.assertEqual(r.game, 'sleigh')
        grid = {(round(x, 3), round(z, 3)) for x, z in (s.grid_slot(i) for i in range(4))}
        self.assertEqual({(round(p.x, 3), round(p.z, 3)) for p in ps}, grid)
        self.assertTrue(all(p.a == math.pi / 2 for p in ps))
        go = r.race_go()
        self.assertAlmostEqual(go - t, s.TRACK['countdown'] - .01, places=4)
        snap = r.snapshot(t)
        self.assertGreater(snap['go'], 2.9)
        self.assertEqual(snap['progress'][ps[0].id], [0, 0, 0.0])
        # Frozen before the start, moving after it.
        x0 = ps[0].x
        steer(ps[0], 1, 0, t=t)
        for k in range(20):
            ps[0].last_input = t + k * s.TICK; r.tick(t + k * s.TICK, s.TICK)
        self.assertEqual(ps[0].x, x0)
        for k in range(20):
            tt = go + .01 + k * s.TICK; ps[0].last_input = tt; r.tick(tt, s.TICK)
        self.assertGreater(ps[0].x, x0 + 2)
        self.assertEqual(r.snapshot(go + 1)['go'], 0)

    def test_pause_holds_the_countdown(self):
        r, (a,), t = contest(['sleigh'], 1)
        left = r.race_go() - t
        self.assertTrue(r.pause(t))
        self.assertAlmostEqual(r.snapshot(t + 20)['go'], round(left, 2))
        self.assertTrue(r.resume(t + 20))
        self.assertAlmostEqual(r.race_go() - (t + 20), left, places=4)

    def drive(self, r, p, t0, seconds):
        t = t0
        for k in range(int(seconds / s.TICK)):
            t = t0 + k * s.TICK; p.last_input = t; r.tick(t, s.TICK)
        return t

    def test_deep_snow_slows_and_boost_speeds_up(self):
        r, (a, b), t = contest(['sleigh'], 2)
        go = r.race_go() + .01
        a.x, a.z = -25, 64.5  # south straight
        b.x, b.z = -25, 85.5  # infield, deep snow
        steer(a, 1, 0); steer(b, 1, 0)
        self.drive(r, a, go, 2.5)
        on, off = a.x + 25, b.x + 25
        self.assertGreater(on, 20)
        self.assertLess(off, on * .7)
        # Boost pad on the start straight: a short turbo and a sound for everybody.
        r2, (c,), t2 = contest(['sleigh'], 1)
        go2 = r2.race_go() + .01
        px, pz = s.BOOST_PADS[0]
        c.x, c.z = px - 3, pz; c.slide_x = s.TRACK['sprint']; steer(c, 1, 0)
        end = self.drive(r2, c, go2, .5)
        self.assertGreater(c.boost_until, end)
        self.assertIn('boost', [e[1] for e in r2.sfx])
        self.assertGreater(r2.snapshot(end)['progress'][c.id][2], 0)

    def test_gates_in_order_laps_finish_and_points_through_gain(self):
        r, (a, b), t = contest(['sleigh'], 2)
        go = r.race_go() + .01
        # Driving gate 0 -> 3 straight across is no shortcut: only the next gate counts.
        x, z, *_ = s.track_point(s.gate_s(3))
        a.x, a.z = x, z
        self.assertFalse(r.sleigh_gate(a, go))
        self.assertEqual(a.checkpoint, 0)

        def lap_around(p, laps, start=0.):
            sc = s.TRACK['finish'] + .5
            for _ in range(int(laps * s.TRACK_LENGTH)):
                sc += 1
                p.x, p.z = s.track_offset(sc, 0)
                r.sleigh_gate(p, go + start)
        lap_around(a, 1)
        self.assertEqual(a.checkpoint, 16)
        self.assertEqual(a.raw, 16 * s.GATE_POINTS + s.LAP_POINTS)
        lap_around(a, 7)
        self.assertEqual(a.checkpoint, 16 * s.RACE_LAPS)
        self.assertEqual(a.place, 1)
        self.assertEqual(a.raw, 8 * (16 * s.GATE_POINTS + s.LAP_POINTS) + s.FINISH_BONUS[0])
        self.assertTrue(any('gewinnt das Schlittenrennen' in e for e in r.events))
        self.assertIn('finish', [e[1] for e in r.sfx])
        # The second sleigh gets second place; the final stretch doubles through gain().
        r.stretch = True
        lap_around(b, 8, 1)
        self.assertEqual(b.place, 2)
        self.assertEqual(b.raw, 2 * (8 * (16 * s.GATE_POINTS + s.LAP_POINTS) + s.FINISH_BONUS[1]))
        self.assertEqual(r.snapshot(go)['progress'][b.id][:2], [128, 2])

    def test_no_jumping_pushing_or_knockback_in_a_sleigh(self):
        r, (a, b), t = contest(['sleigh'], 2)
        a.last_action = -100
        r.action(a, 'jump')
        self.assertEqual(a.vy, 0)
        a.x, a.z, b.x, b.z, a.a = 0, 64.5, 1, 64.5, math.pi / 2
        r.action(a, 'push')
        self.assertEqual((b.kx, b.kz), (0, 0))

    def test_round_reset_clears_race_state(self):
        r, (a,), t = contest(['sleigh', 'treetoss'], 1)
        a.place, a.boost_until, a.checkpoint = 1, t + 99, 50
        r.update_phase(r.started + s.ROUND_US / s.CLOCK_SCALE + .01)
        self.assertEqual((r.game, r.phase), ('treetoss', 'free'))
        self.assertEqual((a.place, a.boost_until, a.checkpoint), (0, 0., 0))


class TreeToss(unittest.TestCase):
    def test_line_up_behind_the_line(self):
        r, ps, t = contest(['treetoss'], 6)
        for p in ps:
            self.assertLess(p.x, s.TOSS['line'])
            self.assertTrue(s.TOSS['field'][0] < p.z < s.TOSS['field'][1])
            self.assertFalse(s.blocked(p.x, p.z))

    def test_fir_only_at_a_pile_and_only_in_the_contest(self):
        r, ps, t = contest(['treetoss'], 1); a = ps[0]
        a.x, a.z = 0, 85.5; a.last_action = -100
        r.action(a, 'interact')
        self.assertEqual(a.item, '')
        x, z, _ = s.STATIONS['firpile2']
        a.x, a.z = x, z; a.last_action = -100
        r.action(a, 'interact')
        self.assertEqual(a.item, 'fir')
        # In the preparation there are no firs.
        r2, (b,) = room(1, ['treetoss'])
        r2.start(30); r2.update_phase(r2.started + 1)
        b.x, b.z = x, z; b.last_action = -100
        r2.action(b, 'interact')
        self.assertEqual(b.item, '')

    def test_power_cycle_and_distance(self):
        self.assertEqual([round(s.toss_power(h), 6) for h in (0, .4, .8, 1.2, 1.6, 2.4)], [0, .5, 1, .5, 0, 1])
        self.assertEqual(s.toss_distance(0), 8)
        self.assertEqual(s.toss_distance(1), 42)
        self.assertAlmostEqual(s.toss_distance(1, True), 47.04)

    def throw(self, r, p, t, hold, a=math.pi / 2):
        p.item = 'fir'; p.a = a
        self.assertTrue(r.toss_charge(p, t))
        return r.toss_release(p, t + hold)

    def test_landing_scores_once_through_gain(self):
        r, (a,), t = contest(['treetoss'], 1)
        a.x, a.z = s.TOSS['line'] - 2, 85.5
        self.assertTrue(self.throw(r, a, t, .8))
        q = r.tosses[-1]
        self.assertEqual(q[9], 0)
        self.assertEqual(q[8], round(a.x + 42 - s.TOSS['line']))
        self.assertEqual(a.item, '')
        self.assertEqual(a.raw, 0)  # nothing before it lands
        r.toss_tick(t + .8 + q[7] - .01)
        self.assertEqual(a.raw, 0)
        r.toss_tick(t + .8 + q[7])
        self.assertEqual(a.raw, q[8])
        self.assertEqual(a.best, q[8])
        self.assertIn('thud', [e[1] for e in r.sfx])
        self.assertTrue(any('Rundenrekord' in e for e in r.events))
        r.toss_tick(t + .9 + q[7])
        self.assertEqual(a.raw, q[8])  # counted once
        snap = r.snapshot(t + .9 + q[7])
        self.assertEqual(snap['progress'][a.id], [q[8], 1, 0])
        self.assertEqual(len(snap['tosses']), 1)
        r.toss_tick(t + .8 + q[7] + s.TOSS_MARKER_SECONDS)
        self.assertEqual(r.tosses, [])
        # Final stretch doubles through gain().
        r.stretch = True
        self.throw(r, a, t + 20, .8)
        q = r.tosses[-1]
        # rc.18: probe the landing time exactly as the server computes it. (t + 20) + .8 is not
        # always t + 20.8 in floating point; the main run after the rc.18 merge hit such a clock.
        self.assertAlmostEqual(q[6], t + 20.8, places=6)
        r.toss_tick(q[6] + q[7] - .01)
        self.assertEqual(a.raw, q[8], 'not before it lands')
        r.toss_tick(q[6] + q[7])
        self.assertEqual(a.raw, 3 * q[8])

    def test_landing_scores_at_awkward_clock_values(self):
        # rc.18: clock values where the old probe at t + 20.8 came a hair before the landing.
        orig = s.now
        try:
            for T in (2014.4378874634265, 65504.735674803844):
                with self.subTest(clock=T):
                    s.now = lambda T=T: T
                    self.test_landing_scores_once_through_gain()
        finally:
            s.now = orig

    def test_foul_out_and_charge_rules(self):
        r, (a,), t = contest(['treetoss'], 1)
        a.x, a.z = s.TOSS['line'] + .5, 85.5  # stepped over the line
        self.throw(r, a, t, .8)
        self.assertEqual(r.tosses[-1][8:10], [0, 1])
        a.x = s.TOSS['line'] - 2
        self.throw(r, a, t + 5, .8, a=0)  # sideways out of the field
        self.assertEqual(r.tosses[-1][8:10], [0, 2])
        n = len(r.tosses)
        # No fir, no charge, or a charge held too long: no throw.
        a.item = ''
        self.assertFalse(r.toss_charge(a, t + 10))
        a.item = 'fir'; a.charge_at = None
        self.assertFalse(r.toss_release(a, t + 10))
        self.assertTrue(r.toss_charge(a, t + 10))
        self.assertFalse(r.toss_release(a, t + 10 + s.TOSS_MAX_HOLD + .01))
        self.assertEqual(a.item, 'fir')
        self.assertTrue(r.toss_charge(a, t + 20))
        self.assertTrue(r.toss_release(a, t + 20 + s.TOSS_MAX_HOLD))
        self.assertEqual(len(r.tosses), n + 1)

    def test_throw_cap(self):
        r, (a,), t = contest(['treetoss'], 1)
        a.x, a.z = s.TOSS['line'] - 2, 85.5
        for k in range(s.TOSS_LIMIT + 5):
            a.item = 'fir'; r.toss_charge(a, t); r.toss_release(a, t + .5)
        self.assertEqual(len(r.tosses), s.TOSS_LIMIT)


class Santa(unittest.TestCase):
    def test_gift_from_santa_with_cooldown_in_free_phases_only(self):
        r, (a,) = room(1)
        t = 1000.
        a.x, a.z = s.SANTA[0], s.SANTA[1] - 1.5
        self.assertTrue(r.santa_gift(a, t))
        self.assertEqual(a.item, 'gift')
        self.assertIn('jingle', [e[1] for e in r.sfx])
        self.assertFalse(r.santa_gift(a, t + 1))  # full hands
        a.item = ''
        self.assertFalse(r.santa_gift(a, t + s.SANTA_COOLDOWN - .01))
        self.assertTrue(r.santa_gift(a, t + s.SANTA_COOLDOWN))
        a.item = ''; a.x = s.SANTA[0] + 4
        self.assertFalse(r.santa_gift(a, t + 200))  # out of reach
        r2, (b,), t2 = contest(['tree'], 1)
        b.x, b.z = s.SANTA[0], s.SANTA[1]
        self.assertFalse(r2.santa_gift(b, t2))  # not during a discipline

    def test_santa_flies_before_each_gift_rain_once(self):
        r, (a,) = room(1)
        t = 1000.; r.next_gift_rain = t + 10
        r.santa_tick(t + 10 - s.SANTA_LEAD - .01)
        self.assertIsNone(r.santa_flight)
        r.santa_tick(t + 10 - s.SANTA_LEAD)
        self.assertEqual(r.santa_flight, t + 10 - s.SANTA_LEAD)
        self.assertTrue(any('Weihnachtsmann fliegt' in e for e in r.events))
        events = len(r.events)
        r.santa_tick(t + 9)
        self.assertEqual(len(r.events), events)  # once per gift rain
        self.assertAlmostEqual(r.snapshot(t + 9)['santa'], s.SANTA_LEAD - 1, places=2)
        a.x, a.z = s.SANTA[0], s.SANTA[1]
        self.assertFalse(r.santa_gift(a, t + 9))  # he is away
        self.assertIsNone(r.snapshot(t + 10 - s.SANTA_LEAD + s.SANTA_FLIGHT_SECONDS)['santa'])

    def test_santa_is_not_solid_but_his_parked_sleigh_is(self):
        self.assertFalse(s.blocked(s.SANTA[0], s.SANTA[1]))
        kinds = {q[6]: q for q in s.WORLD['props'] if q[6] in ('sleigh', 'reindeer')}
        self.assertEqual(set(kinds), {'sleigh', 'reindeer'})
        for q in kinds.values():
            self.assertTrue(s.blocked(q[0], q[1]))
            self.assertFalse(s.on_track(q[0], q[1]))


if __name__ == '__main__':
    unittest.main()
