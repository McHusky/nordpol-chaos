"""rc.17 regression tests: the sledding hill ("Rodelhang") with free sleds in lobby and preparation.

The village houses and the livelier elves are client-only (tests/village.test.js,
tests/avatar.test.js). Every time here is an explicit value, never now(): the clock boundary
harness pins server.now() to adversarial constants (tests/clock_boundaries.py). Interactions read
now(), so they run with it patched to the explicit time."""
import json, math, unittest
from pathlib import Path
from unittest.mock import patch
import server as s

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = json.loads((ROOT / 'public/world-layout.json').read_text(encoding='utf-8'))
SL, HILL = s.SLED, s.HILL
TX, TZ = HILL['top']
HW = HILL['width'] / 2
TOP_RACK, BOTTOM_RACK = s.SLED_RACKS[0], s.SLED_RACKS[1]
T0 = 1000.


class WS:
    closed = False


def room(n=2):
    """A room in the lobby with n online players, all far away from everything."""
    players = [s.Player(f'P{i}', None, WS()) for i in range(n)]
    r = s.Room('ABCDE', players[0], 30)
    for p in players[1:]:
        r.players[p.id] = p
    r.props = []
    for p in players:
        p.x, p.z = -40., 60.
    return r, players


def press(r, p, t):
    p.last_action = -1e9
    with patch.object(s, 'now', return_value=t):
        r.action(p, 'interact')


def steer(p, x, z, t, run=False):
    d = math.hypot(x, z) or 1
    p.mx, p.mz, p.run, p.last_input = x / d, z / d, run, t


def footprint(step=.25):
    """Points of the hill where it has any height at all."""
    u0, u1, v1 = -HILL['plateau'] - HILL['back'], HILL['length'], HW + HILL['side']
    u = u0
    while u <= u1:
        v = -v1
        while v <= v1:
            x, z = TX - u, TZ + v
            if s.hill_height(x, z) > 0:
                yield x, z
            v += step
        u += step


class Layout(unittest.TestCase):
    def test_numbers_come_from_the_world_layout(self):
        self.assertEqual(LAYOUT['sledding'], s.WORLD['sledding'])
        self.assertEqual(HILL, {'top': [40, 85.5], 'height': 3.6, 'length': 16, 'plateau': 3, 'back': 2.4, 'width': 9, 'side': 2.2})
        self.assertEqual(s.SLED_RACKS, [(41.7, 89), (25.5, 77.6), (-7, 52.5), (-17, 3)])
        self.assertEqual((SL['reach'], SL['speed'], SL['sprint'], SL['path'], SL['pull'], SL['grip']), (2.2, 7.5, 9.5, .6, 30, 1.6))

    def test_the_whole_hill_lies_in_the_track_infield(self):
        # The track's edge posts stand 6.85 m beside the centre line; the hill keeps 1 m more.
        # Regression (rc.17 draft): the first hill reached into the inside of the east curve.
        points = list(footprint())
        self.assertGreater(len(points), 1000)
        for x, z in points:
            self.assertFalse(s.on_track(x, z), (x, z))
            self.assertGreater(s.track_coords(x, z)[1], 6.85 + .3, (x, z))

    def test_the_hill_keeps_off_the_toss_field_and_everything_solid(self):
        far = s.TOSS['line'] + s.TOSS['markers'][-1] + 3  # end of the field's side lines
        longest = (s.TOSS['base'] + s.TOSS['reach']) * s.TOSS['runup']
        for x, z in footprint():
            self.assertGreater(x, far, (x, z))
            self.assertGreater(x, s.TOSS['line'] + longest + 5, (x, z))
            self.assertFalse(s.blocked(x, z, 0), (x, z))

    def test_racks_are_reachable_and_the_top_rack_stands_on_the_plateau(self):
        for rx, rz in s.SLED_RACKS:
            self.assertFalse(s.blocked(rx, rz + 1.2), (rx, rz))
            self.assertEqual(s.near_rack(rx, rz + 1.2), (rx, rz))
            self.assertFalse(s.on_track(rx, rz))
        self.assertEqual(s.hill_height(*TOP_RACK), HILL['height'])
        for dx in (-1.25, 1.25):  # both ends of the rack stay on the flat top
            self.assertEqual(s.hill_height(TOP_RACK[0] + dx, TOP_RACK[1]), HILL['height'])
        self.assertEqual(s.hill_height(*BOTTOM_RACK), 0)
        self.assertIsNone(s.near_rack(TOP_RACK[0], TOP_RACK[1] + SL['reach'] + .01))


class Profile(unittest.TestCase):
    def test_reference_heights(self):
        # tests/rodel.test.js checks the same values against public/rodel.js.
        for (x, z), h in {(40, 85.5): 3.6, (42, 85.5): 3.6, (32, 85.5): 1.8, (24, 85.5): 0, (45.4, 85.5): 0,
                          (32, 90): 1.8, (32, 91.1): .9, (32, 92.2): 0, (10, 85.5): 0}.items():
            self.assertAlmostEqual(s.hill_height(x, z), h, places=6, msg=(x, z))

    def test_smooth_everywhere(self):
        # No step at the edges of the plateau, the run, the back or the flanks.
        for x, z in [(TX, TZ), (TX + HILL['plateau'], TZ), (TX - HILL['length'], TZ), (TX + HILL['plateau'] + HILL['back'], TZ),
                     (32, TZ + HW), (32, TZ + HW + HILL['side']), (32, TZ - HW)]:
            for dx, dz in ((.001, 0), (0, .001)):
                self.assertLess(abs(s.hill_height(x + dx, z + dz) - s.hill_height(x - dx, z - dz)), .01, (x, z))

    def test_symmetric_and_downhill_towards_west(self):
        for u in range(1, 16):
            x = TX - u
            gx, gz = s.hill_slope(x, TZ)
            self.assertGreater(gx, 0, x)
            self.assertAlmostEqual(gz, 0, places=9)
            for v in (1, 3, 5.5):
                self.assertAlmostEqual(s.hill_height(x, TZ + v), s.hill_height(x, TZ - v), places=12)
        self.assertLess(s.hill_slope(TX + HILL['plateau'] + 1, TZ)[0], 0)  # the back falls towards east
        self.assertGreater(s.hill_slope(32, TZ + 5.5)[1], -1e9)
        self.assertLess(s.hill_slope(32, TZ + 5.5)[1], 0)  # the north flank falls towards north


class Velocity(unittest.TestCase):
    def rider(self, x, z, mx=0., mz=0., run=False):
        p = s.Player('R', None, WS())
        p.x, p.z, p.mx, p.mz, p.run, p.slide_x, p.slide_z = x, z, mx, mz, run, 0., 0.
        return p

    def test_reference_steps(self):
        # tests/rodel.test.js runs the same five steps in public/rodel.js.
        p = self.rider(32, 85.5)
        for _ in range(5):
            v = s.sled_velocity(p, .05)
        self.assertAlmostEqual(v[0], -3.495499, places=5)
        self.assertAlmostEqual(v[1], 0, places=9)
        p = self.rider(10, 50, 1, 0, True)
        for _ in range(5):
            v = s.sled_velocity(p, .05)
        self.assertAlmostEqual(v[0], 3.13196, places=5)

    def test_the_slope_pulls_downhill_without_input(self):
        p = self.rider(32, 85.5)
        for _ in range(60):
            vx, vz = s.sled_velocity(p, .05)
        self.assertLess(vx, -8)

    def test_no_way_uphill_on_the_steep_part(self):
        p = self.rider(TX - HILL['length'] / 2, TZ, 1, 0, True)
        for _ in range(200):
            vx, _ = s.sled_velocity(p, .05)
        self.assertLess(vx, 0)

    def test_flat_ground_paths_and_scale(self):
        snow, path = self.rider(-40, 60, 1, 0), self.rider(0, 50, 1, 0)
        self.assertFalse(s.on_path(-40, 60)); self.assertTrue(s.on_path(0, 50))
        for _ in range(200):
            a = s.sled_velocity(snow, .05)[0]; b = s.sled_velocity(path, .05)[0]
        self.assertAlmostEqual(a, SL['speed'], places=3)
        self.assertAlmostEqual(b, SL['speed'] * SL['path'], places=3)
        fast = self.rider(-40, 60, 1, 0, True)
        for _ in range(200):
            c = s.sled_velocity(fast, .05, 1.25)[0]
        self.assertAlmostEqual(c, SL['sprint'] * 1.25, places=3)

    def test_gliding_out_after_the_input_stops(self):
        p = self.rider(-40, 60, 1, 0, True)
        for _ in range(100):
            s.sled_velocity(p, .05)
        p.mx = 0.
        v1 = s.sled_velocity(p, .05)[0]
        self.assertGreater(v1, 8)  # a sled glides instead of stopping like a walking elf
        for _ in range(100):
            v = s.sled_velocity(p, .05)[0]
        self.assertLess(v, .1)


class Interact(unittest.TestCase):
    def test_take_and_return_a_sled(self):
        r, (a, b) = room()
        a.x, a.z = BOTTOM_RACK[0], BOTTOM_RACK[1] + 1
        press(r, a, T0)
        self.assertTrue(a.sled)
        self.assertEqual(r.sfx[-1][1:5], ['sled', a.x, a.z, a.id])
        press(r, a, T0 + 1)
        self.assertFalse(a.sled)
        self.assertEqual((a.slide_x, a.slide_z), (0., 0.))
        self.assertEqual([e[1] for e in r.sfx].count('sled'), 2)

    def test_nothing_away_from_a_rack(self):
        r, (a, b) = room()
        a.x, a.z = BOTTOM_RACK[0], BOTTOM_RACK[1] + SL['reach'] + .1
        press(r, a, T0)
        self.assertFalse(a.sled)
        self.assertFalse(any(e[1] == 'sled' for e in r.sfx))

    def test_the_rack_comes_before_a_gift_on_the_ground(self):
        r, (a, b) = room()
        a.x, a.z = BOTTOM_RACK[0], BOTTOM_RACK[1] + 1
        r.props = [[1, a.x + .5, a.z]]
        press(r, a, T0)
        self.assertTrue(a.sled); self.assertEqual(a.item, '')
        press(r, a, T0 + 1)  # getting off again does not pick up the gift either
        self.assertFalse(a.sled); self.assertEqual(a.item, ''); self.assertEqual(len(r.props), 1)

    def test_no_sled_while_busy(self):
        for setup in (lambda p: setattr(p, 'seat', 'bench'), lambda p: setattr(p, 'y', .5), lambda p: setattr(p, 'work', .3)):
            r, (a, b) = room()
            a.x, a.z = BOTTOM_RACK[0], BOTTOM_RACK[1] + 1
            setup(a)
            self.assertFalse(r.toggle_sled(a, T0))
            self.assertFalse(a.sled)

    def test_no_sled_in_a_contest_or_while_paused(self):
        r, (a, b) = room()
        r.start(30)
        r.update_phase(r.started + s.FREE_US / s.CLOCK_SCALE + .01)
        self.assertEqual(r.phase, 'contest')
        a.x, a.z = BOTTOM_RACK[0], BOTTOM_RACK[1] + 1
        self.assertFalse(r.toggle_sled(a, T0)); self.assertFalse(a.sled)
        r2, (c, _) = room()
        r2.paused_at = T0
        c.x, c.z = BOTTOM_RACK[0], BOTTOM_RACK[1] + 1
        self.assertFalse(r2.toggle_sled(c, T0)); self.assertFalse(c.sled)

    def test_preparation_allows_sleds(self):
        r, (a, b) = room()
        r.start(30)
        r.update_phase(r.started + .01)
        self.assertEqual(r.phase, 'free')
        a.x, a.z = TOP_RACK[0], TOP_RACK[1] - 1
        self.assertTrue(r.toggle_sled(a, T0)); self.assertTrue(a.sled)

    def test_no_seat_on_a_sled(self):
        x, z = s.SEATS[0][1], s.SEATS[0][3]
        for sled in (False, True):
            r, (a, b) = room()
            a.x, a.z, a.sled = x, z + .5, sled
            r.sit(a, T0)
            self.assertEqual(bool(a.seat), not sled)


class Ride(unittest.TestCase):
    def test_downhill_from_the_top(self):
        r, (a, b) = room()
        a.x, a.z, a.sled = TX - 1, TZ, True
        a.last_input = T0
        t = T0
        for _ in range(60):
            t += .05; r.tick(t, .05)
        self.assertLess(a.x, TX - 8)
        self.assertAlmostEqual(a.z, TZ, places=6)
        self.assertGreater(a.stats['sledspeed'], 25)
        self.assertTrue(a.sled)

    def test_faster_than_walking_on_flat_snow_and_slower_on_paths(self):
        r, (a, b) = room()
        a.x, a.z, a.sled = -40., 60., True
        t = T0
        for _ in range(100):
            steer(a, 1, 0, t); t += .05; r.tick(t, .05)
        self.assertAlmostEqual(a.slide_x, SL['speed'], places=2)
        self.assertGreater(SL['speed'], 6)  # walking speed
        self.assertEqual(a.stats['sledspeed'], round(SL['speed'] * 3.6))

    def test_walls_stop_the_sled(self):
        r, (a, b) = room()
        ox, oz, hx, hz = s.OBSTACLES[-1]  # the last pine beside the hill
        a.x, a.z, a.sled = ox - hx - 1, oz, True
        t = T0
        for _ in range(60):
            steer(a, 1, 0, t); t += .05; r.tick(t, .05)
        self.assertLess(a.x, ox - hx)
        self.assertLess(abs(a.slide_x), 9)

    def test_a_knockdown_a_contest_and_clear_chaos_end_the_ride(self):
        r, (a, b) = room()
        a.sled = True; a.knock_until = T0 + 1
        r.tick(T0, .05)
        self.assertFalse(a.sled)
        a.sled = True; a.knock_until = 0.
        r.clear_chaos()
        self.assertFalse(a.sled)
        r.start(30)
        t = r.started + s.FREE_US / s.CLOCK_SCALE + .01
        r.update_phase(t)
        self.assertEqual(r.phase, 'contest')
        a.sled = True
        r.tick(t, .05)
        self.assertFalse(a.sled)


class Snapshot(unittest.TestCase):
    def test_who_rides_is_in_the_snapshot(self):
        r, (a, b, c) = room(3)
        a.sled = True; b.sled = True; b.ws = None  # offline riders are left out
        snap = r.snapshot(T0)
        self.assertEqual(snap['sleds'], [a.id])
        self.assertEqual(len(next(row for row in snap['p'] if row[0] == a.id)), len(c.data(T0)))  # rows unchanged
        r.phase = 'contest'
        self.assertEqual(r.snapshot(T0)['sleds'], [])

    def test_award(self):
        rows = {row[0]: row for row in s.AWARDS}
        self.assertEqual(rows['sledspeed'], ('sledspeed', '💨', 'Rodel-Rakete', 'max', '{} km/h', '{} km/h'))
        keys = [row[0] for row in s.AWARDS]
        self.assertEqual(keys.index('sledspeed'), keys.index('punches') + 1)
        r, (a, b) = room()
        a.stats = {'sledspeed': 41}; b.stats = {'sledspeed': 63}
        by = {row[1]: row for row in r.compute_awards()}
        self.assertEqual(by['Rodel-Rakete'][2:], [['P1'], '63 km/h'])


if __name__ == '__main__':
    unittest.main()
