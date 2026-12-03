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


if __name__ == '__main__':
    unittest.main()
