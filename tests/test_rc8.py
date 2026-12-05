"""rc.8 regression tests: lag-compensated punching and market stalls."""
import math, pathlib, re, unittest
import server as s


class WS:
    closed = False


class LagCompensatedPunch(unittest.TestCase):
    def setUp(self):
        self.p = s.Player('A', None, WS()); self.q = s.Player('B', None, WS())
        self.r = s.Room('ABCDE', self.p, 30); self.r.players[self.q.id] = self.q; self.t = s.now()
        self.p.x, self.p.z, self.p.a = 10, 15, 0.

    def test_hits_where_the_attacker_saw_a_running_target(self):
        # The target ran out of reach within the last 0.1 s; the attacker still saw it close.
        self.q.trail = [(self.t - .1, 10, 16.8, 0.)]
        self.q.x, self.q.z = 10, 18.2
        self.r.punch(self.p, self.t)
        self.assertGreater(self.q.knock_until, self.t)
        self.assertEqual([x[1] for x in self.r.sfx], ['punch', 'bonk'])

    def test_old_or_far_trail_samples_do_not_count(self):
        self.q.trail = [(self.t - .45, 10, 16.5, 0.)]
        self.q.x, self.q.z = 10, 18.2
        self.r.punch(self.p, self.t)
        self.assertEqual(self.q.knock_until, 0)

    def test_attacker_turns_toward_the_hit_and_knockback_points_away(self):
        self.q.x, self.q.z = 11.2, 16.6  # ahead and to the side, inside the wider cone
        self.r.punch(self.p, self.t)
        self.assertGreater(self.q.knock_until, self.t)
        self.assertAlmostEqual(self.p.a, math.atan2(1.2, 1.6) % math.tau, places=3)
        self.assertGreater(self.q.kx, 0); self.assertGreater(self.q.kz, 0)

    def test_tick_records_a_short_trail(self):
        self.q.mx = 1; self.q.last_input = self.t
        for i in range(30):
            self.r.tick(self.t + i * s.TICK, s.TICK)
        self.assertTrue(self.q.trail)
        self.assertLessEqual(self.q.trail[-1][0] - self.q.trail[0][0], s.TRAIL_SECONDS + 1e-9)


class MarketStalls(unittest.TestCase):
    def setUp(self):
        self.p = s.Player('A', None, WS()); self.r = s.Room('ABCDE', self.p, 30); self.t = s.now()
        # The 18 randomly placed gifts could lie right at a stall; E would then pick up the gift
        # instead of using the stall (rc.11: seen reproducibly in clock_boundaries.py).
        self.r.props = []

    def stand_at(self, treat):
        x, z, w, d, _ = next(st for st in s.STALLS if st[4] == treat)
        self.p.x, self.p.z = x, z + d / 2 + .8

    def test_cocoa_speeds_up_for_a_while_and_has_a_cooldown(self):
        self.stand_at('cocoa'); x0, z0 = self.p.x, self.p.z
        self.p.mz = 1; self.p.last_input = self.t; self.r.tick(self.t, .05); plain = self.p.z - z0
        self.p.x, self.p.z = x0, z0
        self.assertTrue(self.r.stall_treat(self.p, self.t))
        self.assertEqual(self.p.data(self.t)[23:25], ['cocoa', s.BUFF_SECONDS])
        self.assertEqual([e[1] for e in self.r.sfx], ['treat'])
        self.p.last_input = self.t; self.r.tick(self.t, .05)
        self.assertAlmostEqual((self.p.z - z0) / plain, s.COCOA_SPEED, places=3)
        self.assertFalse(self.r.stall_treat(self.p, self.t + 5))
        self.assertGreater(self.p.data(self.t + 5)[25], 0)
        self.assertEqual(self.p.data(self.t + s.BUFF_SECONDS + .1)[23:25], ['', 0])
        self.assertTrue(self.r.stall_treat(self.p, self.t + s.STALL_COOLDOWN + .1))

    def test_gingerbread_jumps_higher_only_while_active(self):
        self.stand_at('gingerbread'); self.r.stall_treat(self.p, s.now())
        self.r.action(self.p, 'jump'); self.assertAlmostEqual(self.p.vy, 5.5 * s.GINGERBREAD_JUMP)
        self.p.y = self.p.vy = 0; self.p.buff_until = 0
        self.r.action(self.p, 'jump'); self.assertAlmostEqual(self.p.vy, 5.5)

    def test_gift_stall_needs_free_hands_and_e_reaches_it(self):
        self.stand_at('gift'); self.p.item = 'cookie'
        self.assertFalse(self.r.stall_treat(self.p, self.t)); self.assertEqual(self.p.last_stall, -100.)
        self.p.item = ''; self.r.action(self.p, 'interact'); self.assertEqual(self.p.item, 'gift')
        self.assertGreater(self.p.last_stall, 0)

    def test_stalls_only_serve_in_lobby_and_preparation_and_far_away_nothing(self):
        self.stand_at('cocoa'); self.r.phase = 'contest'
        self.assertFalse(self.r.stall_treat(self.p, self.t))
        self.r.phase = 'lobby'; self.p.x += 6
        self.assertFalse(self.r.stall_treat(self.p, self.t))
        self.stand_at('cocoa'); self.assertTrue(self.r.stall_treat(self.p, self.t))
        self.r.clear_chaos(); self.assertEqual(self.p.data(self.t)[23], '')

    def test_buff_does_not_carry_into_a_contest(self):
        self.stand_at('cocoa'); self.r.stall_treat(self.p, self.t); self.r.phase = 'contest'
        self.assertFalse(self.r.buffed(self.p, 'cocoa', self.t + 1))

    def test_client_stall_table_matches_server(self):
        js = (pathlib.Path(s.ROOT) / 'market.js').read_text(encoding='utf-8')
        treats = re.search(r"STALL_TREATS=Object.freeze\(\[([^\]]*)\]", js).group(1)
        self.assertEqual(tuple(re.findall(r"'(\w+)'", treats)), s.STALL_TREATS)
        for name in ('STALL_REACH', 'BUFF_SECONDS', 'STALL_COOLDOWN', 'COCOA_SPEED'):
            self.assertEqual(float(re.search(name + r"=([\d.]+);", js).group(1)), float(getattr(s, name)))
        self.assertEqual(len(s.STALLS), 6)


class LowObstacles(unittest.TestCase):
    """rc.8: benches can be jumped over and stood on; fences need a high jump."""
    def setUp(self):
        self.p = s.Player('A', None, WS()); self.r = s.Room('ABCDE', self.p, 30); self.t = s.now()

    def run_ticks(self, seconds, mz=1.):
        for _ in range(round(seconds / s.TICK)):
            self.t += s.TICK; self.p.mz = mz; self.p.last_input = self.t; self.r.tick(self.t, s.TICK)

    def place_before(self, kind, x, z):
        q = next(q for q in s.WORLD['props'] if q[6] == kind and q[0] == x and q[1] == z)
        self.p.x, self.p.z, self.p.y, self.p.vy = q[0], q[1] - q[3] / 2 - .45 - .25, 0., 0.
        return q

    def test_only_benches_and_fences_are_low(self):
        tops = {}
        for (ox, oz, hx, hz), top in zip(s.OBSTACLES, s.OBSTACLE_TOPS):
            q = next((q for q in s.WORLD['props'] if q[0] == ox and q[1] == oz and abs(q[2] / 2 - hx) < 1e-6 and abs(q[3] / 2 - hz) < 1e-6), None)
            tops.setdefault(q[6] if q else 'wall', set()).add(top)
        self.assertEqual(tops['bench'], {.8}); self.assertEqual(tops['benchSouth'], {.8}); self.assertEqual(tops['fence'], {1.25})
        for kind in ('wall', 'belt', 'stall', 'pine', 'lamp', 'oven'): self.assertEqual(tops[kind], {math.inf}, kind)

    def test_walking_into_a_bench_is_still_blocked(self):
        q = self.place_before('bench', -10, 11); self.run_ticks(1.)
        self.assertLess(self.p.z, q[1] - q[3] / 2 - .45 + 1e-6); self.assertEqual(self.p.y, 0)

    def test_jump_over_a_bench_and_land_behind_it(self):
        q = self.place_before('bench', -10, 11); self.r.action(self.p, 'jump'); self.run_ticks(1.)
        self.assertGreater(self.p.z, q[1] + q[3] / 2 + .45); self.assertEqual(self.p.y, 0); self.assertEqual(self.p.vy, 0)

    def test_stand_on_a_bench_jump_again_and_step_off(self):
        q = self.place_before('bench', -10, 11); self.r.action(self.p, 'jump')
        for _ in range(40):
            self.run_ticks(s.TICK)
            if self.p.z > q[1] - .2: break
        self.run_ticks(.8, mz=0.)
        self.assertEqual(self.p.y, .8); self.assertEqual(self.p.vy, 0)
        self.r.action(self.p, 'jump'); self.assertGreater(self.p.vy, 5)
        self.run_ticks(1.2, mz=1.)
        self.assertGreater(self.p.z, q[1] + q[3] / 2 + .45); self.assertEqual(self.p.y, 0)

    def test_fences_need_a_high_jump(self):
        q = self.place_before('fence', -7, -28); self.r.action(self.p, 'jump'); self.run_ticks(1.)
        self.assertLess(self.p.z, q[1]); self.assertEqual(self.p.y, 0)
        self.place_before('fence', -7, -28); self.p.buff, self.p.buff_until = 'gingerbread', s.now() + 60
        self.r.action(self.p, 'jump'); self.run_ticks(1.2)
        self.assertGreater(self.p.z, q[1] + q[3] / 2 + .45); self.assertEqual(self.p.y, 0)

    def test_client_uses_the_same_heights(self):
        js = (pathlib.Path(s.ROOT) / 'motion.js').read_text(encoding='utf-8')
        # rc.12 adds the award podium (its steps are as easy to climb as a bench), rc.18 the
        # benches facing the fireplace in the Wichtelstube.
        self.assertIn("JUMPABLE=Object.freeze({bench:0,benchSouth:0,fence:.1,podium:0})", js)
        self.assertEqual(s.JUMPABLE, {'bench': 0., 'benchSouth': 0., 'fence': .1, 'podium': 0.})


class GoldenBells(unittest.TestCase):
    def setUp(self):
        self.p = s.Player('A', None, WS()); self.r = s.Room('ABCDE', self.p, 30); self.t = s.now()

    def stand_by(self, i):
        x, z, _ = s.BELLS[i]
        for dx, dz in ((1.1, 0), (-1.1, 0), (0, 1.1), (0, -1.1)):
            if not s.blocked(x + dx, z + dz) and s.clear_line(x + dx, z + dz, x, z, ignore_end=True):
                self.p.x, self.p.z, self.p.y = x + dx, z + dz, 0.; return
        self.fail(f'bell {i} has no reachable side')

    def test_every_bell_is_reachable_and_not_indoors(self):
        self.assertEqual(len(s.BELLS), 8)
        for i in range(len(s.BELLS)): self.stand_by(i)

    def test_ringing_all_bells_counts_once_and_announces_the_finder(self):
        for i in range(len(s.BELLS)):
            self.stand_by(i)
            if s.BELLS[i][2] > 2: self.p.y = .8  # the high bell: from the bench
            self.assertTrue(self.r.ring_bell(self.p, self.t))
            self.assertTrue(self.p.bells >> i & 1)
            self.assertTrue(self.r.ring_bell(self.p, self.t))  # ringing again is allowed, counts once
        self.assertEqual(self.p.bells, s.ALL_BELLS); self.assertEqual(self.p.data(self.t)[26], s.ALL_BELLS)
        self.assertEqual(sum('Glöckchen' in e for e in self.r.events), 1)
        self.assertEqual({e[1] for e in self.r.sfx}, {'bell'})

    def test_high_bell_needs_a_jump_or_the_bench(self):
        i = next(i for i, b in enumerate(s.BELLS) if b[2] > 2)
        self.stand_by(i); self.assertFalse(self.r.ring_bell(self.p, self.t)); self.assertEqual(self.p.bells, 0)
        self.p.y = .5; self.assertTrue(self.r.ring_bell(self.p, self.t))

    def test_bells_only_in_lobby_and_preparation_and_e_reaches_them(self):
        self.stand_by(0); self.r.phase = 'contest'
        self.assertFalse(self.r.ring_bell(self.p, self.t))
        self.r.phase = 'lobby'; self.p.item = 'gift'; self.r.action(self.p, 'interact')
        self.assertEqual(self.p.bells, 1); self.assertEqual(self.p.item, 'gift')
        self.p.x += 5; self.p.last_action = 0; self.assertFalse(self.r.ring_bell(self.p, self.t))


class GiftRain(unittest.TestCase):
    def setUp(self):
        self.p = s.Player('A', None, WS()); self.r = s.Room('ABCDE', self.p, 30); self.t = s.now()

    def test_rain_drops_reachable_gifts_on_the_square_and_reschedules(self):
        before = len(self.r.props); self.r.next_gift_rain = self.t
        placed = self.r.gift_rain_tick(self.t)
        self.assertGreater(placed, 0); self.assertEqual(len(self.r.props), before + placed)
        for _, x, z in self.r.props[before:]:
            self.assertFalse(s.blocked(x, z, .5)); self.assertFalse(s.indoors(x, z)); self.assertLess(math.hypot(x, z - 4), 26.01)
        self.assertGreaterEqual(self.r.next_gift_rain, self.t + s.GIFT_RAIN_EVERY[0])
        self.assertTrue(any('Geschenkeregen' in e for e in self.r.events))
        self.assertEqual(self.r.gift_rain_tick(self.t + 1), 0)

    def test_rain_respects_the_prop_cap_and_contests(self):
        self.r.next_gift_rain = self.t
        while len(self.r.props) < 40: self.r.add_prop(-30 + len(self.r.props) * .9, -12) or self.r.props.append([999 + len(self.r.props), 0, 0])
        self.assertEqual(self.r.gift_rain_tick(self.t), 0); self.assertEqual(len(self.r.props), 40)
        self.r.props = []; self.r.phase = 'contest'; self.r.next_gift_rain = self.t
        self.assertEqual(self.r.gift_rain_tick(self.t), 0); self.assertEqual(self.r.props, [])

    def test_first_rain_comes_after_the_room_opens(self):
        r = s.Room('FGHIJ', s.Player('B', None, WS()), 30)
        self.assertGreaterEqual(r.next_gift_rain - s.now(), s.GIFT_RAIN_FIRST[0] - 1)


class SmokeTestAssumptions(unittest.TestCase):
    def test_medium_detail_range_covers_the_spawn_ring(self):
        # browser_smoke.py checks both elves' hats on "medium": the detailed-model range must
        # reach any second spawn, even with the camera fully zoomed out behind the first elf.
        src = (pathlib.Path(__file__).resolve().parent.parent / 'public' / 'babylon-renderer.js').read_text(encoding='utf-8')
        lod = float(re.search(r'medium:\{[^}]*\blod:([\d.]+)', src).group(1))
        cam = (pathlib.Path(__file__).resolve().parent.parent / 'public' / 'camera.js').read_text(encoding='utf-8')
        max_zoom = float(re.search(r'clamp\(zoom,[\d.]+,([\d.]+)\)', cam).group(1))
        ring = max(math.hypot(*s.spawn()) for _ in range(400))
        self.assertLessEqual(ring, 9.0)
        self.assertLess(2 * 9.0 + max_zoom, lod)


if __name__ == '__main__':
    unittest.main()
