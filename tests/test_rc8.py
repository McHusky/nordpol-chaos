"""rc.8 regression tests: lag-compensated punching."""
import math, unittest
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


if __name__ == '__main__':
    unittest.main()
