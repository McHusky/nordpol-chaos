"""rc.18: walkable rooms (Wichtelstube and Café Zuckerstern) in the village."""
import json, math, pathlib, random, re, subprocess, unittest
import server as s

ROOT = pathlib.Path(__file__).resolve().parents[1]
class WS: closed = False


def rooms():
    return [b for b in s.WORLD['buildings'] if b[7] == 'room']


class RoomLayout(unittest.TestCase):
    def test_two_rooms_and_their_kinds(self):
        self.assertEqual([b[0] for b in rooms()], ['lodgeWest', 'lodgeEast'])
        self.assertEqual(s.WORLD['rooms']['kinds'], {'lodgeWest': 'stube', 'lodgeEast': 'cafe'})
        # The other houses stay solid, the workshops stay open buildings.
        self.assertEqual(sorted(b[0] for b in s.WORLD['buildings'] if b[7] is False), ['forestHut', 'marketEast', 'marketWest', 'northHut'])
        self.assertEqual(sorted(b[0] for b in s.WORLD['buildings'] if b[7] is True), ['bakery', 'factory'])

    def test_walls_match_the_browser_formula(self):
        js = json.loads(subprocess.run(['node', '--input-type=module', '-e',
            "import {roomWalls} from './public/village.js';import {WORLD} from './public/world-layout.js';"
            "console.log(JSON.stringify(WORLD.buildings.filter(b=>b[7]==='room').map(([,x,z,w,d])=>roomWalls(x,z,w,d))))"],
            cwd=ROOT, capture_output=True, text=True, check=True).stdout)
        for b, segments in zip(rooms(), js):
            _, x, z, w, d, h, col, _ = b
            mine = [q[:4] for q in s.WORLD['walls'] if abs(q[0] - x) <= w / 2 and abs(q[1] - z) <= d / 2]
            self.assertEqual(len(mine), 5)
            for a, c in zip(sorted(mine), sorted(segments)):
                for u, v in zip(a, c): self.assertAlmostEqual(u, v, places=3)
            self.assertTrue(all(q[4] == h for q in s.WORLD['walls'] if q[:4] in mine))

    def test_doorway_is_open_and_the_rest_of_the_walls_are_closed(self):
        for _, x, z, w, d, *_ in rooms():
            front = z + d / 2
            self.assertTrue(s.clear_line(x, front + 3, x, z, margin=.45), 'through the doorway')
            self.assertFalse(s.blocked(x, front - .2))
            for dx in (-w / 2 + .6, -2, 2, w / 2 - .6):
                self.assertFalse(s.clear_line(x + dx, front + 2, x + dx, z), f'front wall at {dx}')
            self.assertFalse(s.clear_line(x, z, x, z - d / 2 - 2), 'back wall')
            for q in (-1, 1): self.assertFalse(s.clear_line(x, z, x + q * (w / 2 + 2), z), 'side wall')
            self.assertTrue(s.indoors(x, z) and s.indoors(x - 3, z + 2) and not s.indoors(x, front + 1))

    def test_furniture_leaves_a_path_from_the_door_to_the_treats(self):
        for _, x, z, w, d, *_ in rooms():
            front = z + d / 2
            treat = next(t for t in s.ROOM_STALLS if abs(t[0] - x) < w / 2 and abs(t[1] - z) < d / 2)
            tx, tz, tw, td, _ = treat
            # Stand in reach of the treat and walk there from the doorway in two straight legs.
            spot = next((px, pz) for px, pz in [(tx, tz + td / 2 + .8), (tx + tw / 2 + .8, tz), (tx - tw / 2 - .8, tz)] if not s.blocked(px, pz))
            self.assertLessEqual(s.stall_distance(treat, *spot), s.STALL_REACH)
            mid = (x, spot[1]) if not s.blocked(x, spot[1]) else (spot[0], front - 1)
            self.assertTrue(s.clear_line(x, front + 1, *mid, margin=.44) and s.clear_line(*mid, *spot, margin=.44), (x, mid, spot))


class RoomWalk(unittest.TestCase):
    def setUp(self):
        self.p = s.Player('A', None, WS()); self.r = s.Room('ABCDE', self.p, 30); self.t = s.now(); self.r.props = []

    def walk(self, seconds, mx=0., mz=0.):
        for _ in range(round(seconds / s.TICK)):
            self.t += s.TICK; self.p.mx, self.p.mz = mx, mz; self.p.last_input = self.t; self.r.tick(self.t, s.TICK)

    def test_walk_in_through_the_doorway_but_not_through_a_wall(self):
        for _, x, z, w, d, *_ in rooms():
            self.p.x, self.p.z, self.p.a = x, z + d / 2 + 3, math.pi
            self.walk(1.6, mz=-1.)
            self.assertLess(self.p.z, z + d / 2 - .5, 'inside the room'); self.assertTrue(s.indoors(self.p.x, self.p.z))
            self.p.x, self.p.z = x - 3.1, z + d / 2 + 2
            self.walk(1.6, mz=-1.)
            self.assertGreater(self.p.z, z + d / 2 + .4, 'the front wall beside the door stops the elf')

    def test_benches_in_the_stube_face_the_fireplace(self):
        fire = next(q for q in s.WORLD['props'] if q[6] == 'fireplace')
        seats = [q for q in s.SEATS if s.SEAT_ANGLE[q[0]] == math.pi]
        self.assertEqual(len(seats), 4)
        for key, x, z, front in seats:
            self.assertLess(front, z, 'you stand up towards the fire'); self.assertGreater(front, fire[1] + fire[3] / 2 + .45)
            self.assertFalse(s.blocked(x, front))
            self.p.seat = ''; self.p.x, self.p.z, self.p.last_seat = x, front, -100.
            self.r.sit(self.p, self.t)
            self.assertEqual(self.p.seat, key); self.assertEqual(self.p.a, math.pi)
            self.r.stand(self.p); self.assertFalse(s.blocked(self.p.x, self.p.z)); self.assertLess(self.p.z, z)
        # Café and outdoor benches keep facing +z.
        self.assertEqual({s.SEAT_ANGLE[q[0]] for q in s.SEATS if q not in seats}, {0.})
        self.assertEqual(len(s.SEATS), 20)

    def test_cafe_counter_pours_cocoa_and_the_stube_table_serves_gingerbread(self):
        self.assertEqual(len(s.STALLS), 6, 'the market stalls stay the same')
        for treat, buff in (('cocoa', 'cocoa'), ('gingerbread', 'gingerbread')):
            x, z, w, d, _ = next(q for q in s.ROOM_STALLS if q[4] == treat)
            spot = next((px, pz) for px, pz in [(x, z + d / 2 + .8), (x + w / 2 + .8, z), (x - w / 2 - .8, z)] if not s.blocked(px, pz))
            self.p.x, self.p.z, self.p.last_stall, self.p.last_action, self.p.item = *spot, -100., -100., ''
            self.r.action(self.p, 'interact')
            self.assertEqual(self.p.data(s.now())[23], buff, treat); self.assertTrue(s.indoors(*spot))
            self.r.phase = 'contest'; self.p.last_stall = -100.; self.p.buff = ''
            self.assertFalse(self.r.stall_treat(self.p, s.now()), 'only in lobby and preparation'); self.r.phase = 'lobby'

    def test_no_gifts_snow_or_spawns_inside_the_rooms(self):
        for _ in range(200):
            x, z = s.spawn()
            self.assertFalse(any(abs(x - b[1]) < b[3] / 2 and abs(z - b[2]) < b[4] / 2 for b in rooms()) and s.blocked(x, z))
        for _, x, z, *_ in rooms(): self.assertFalse(s.snowy(x, z))


class Signposts(unittest.TestCase):
    def test_posts_block_but_leave_paths_and_race_free(self):
        posts = [q for q in s.WORLD['props'] if q[6] == 'signpost']
        self.assertEqual(len(posts), len(s.WORLD['signs']), 'one collision prop per signpost')
        for x, z, *_ in posts:
            self.assertTrue(s.blocked(x, z)); self.assertFalse(s.blocked(x + 1.2, z)); self.assertFalse(s.blocked(x - 1.2, z))
            for px, pz, pw, pd in s.WORLD['paths']:
                self.assertFalse(abs(x - px) < pw / 2 + .4 and abs(z - pz) < pd / 2 + .4, 'post beside the path')
        race = s.WORLD['race']
        for (ax, az), (bx, bz) in zip(race, race[1:] + race[:1]):
            self.assertTrue(s.clear_line(ax, az, bx, bz, margin=.3, obstacles=[(x, z, .18, .18) for x, z, *_ in posts]), 'race line')


class PartyGaudi(unittest.TestCase):
    """rc.18 package A: group dance, Doppelsitzer, ice patches and the plaza cannon."""
    def setUp(self):
        self.p = s.Player('A', None, WS()); self.r = s.Room('ABCDE', self.p, 30); self.t = s.now(); self.r.props = []

    def add(self, x, z):
        q = s.Player('B', None, WS()); q.x, q.z = x, z; self.r.players[q.id] = q; return q

    def walk(self, seconds, mx=0., mz=0., run=False):
        for _ in range(round(seconds / s.TICK)):
            self.t += s.TICK; self.p.mx, self.p.mz, self.p.run = mx, mz, run; self.p.last_input = self.t; self.r.tick(self.t, s.TICK)

    def test_group_dance_syncs_and_announces_once(self):
        self.p.x, self.p.z = 0, 30
        b, c, far = self.add(1.5, 30), self.add(-1.5, 31), self.add(20, 30)
        t = self.t
        self.assertTrue(self.r.emote(b, 'dance', t)); self.assertTrue(self.r.emote(far, 'dance', t + .2))
        self.assertTrue(self.r.emote(c, 'dance', t + .5)); self.assertEqual(b.emote_at, c.emote_at, 'two dancers start in sync')
        self.assertTrue(self.r.emote(self.p, 'dance', t + 1))
        self.assertEqual({b.emote_at, c.emote_at, self.p.emote_at}, {t + 1}); self.assertEqual(far.emote_at, t + .2, 'too far away')
        self.assertEqual([e[1] for e in self.r.sfx].count('groupdance'), 1); self.assertIn('Gruppentanz', self.r.events[-1])
        self.assertEqual(self.p.stats.get('groupdances'), 1)
        # A different emote does not join the circle; the cooldown keeps the announcement rare.
        d = self.add(.5, 29); self.r.emote(d, 'wave', t + 1.4); self.assertNotEqual(d.emote_at, t + 1)
        for q in (b, c, self.p): q.last_emote = -100.
        for q in (b, c, self.p): self.r.emote(q, 'cheer', t + 2)
        self.assertEqual([e[1] for e in self.r.sfx].count('groupdance'), 1)

    def test_doppelsitzer_hop_on_ride_along_and_off(self):
        rx, rz = s.SLED_RACKS[3]
        d = self.add(rx, rz + 2); d.sled = True; d.a = 0.
        self.p.x, self.p.z, self.p.last_action = rx + 1.2, rz + 2, -100.
        self.r.action(self.p, 'interact')
        self.assertEqual(self.p.ride, d.id); self.assertEqual(self.p.data(self.t)[28], d.id)
        e = self.add(rx - 1.2, rz + 2); e.last_action = -100.; self.r.action(e, 'interact'); self.assertEqual(e.ride, '', 'one passenger per sled')
        # The passenger stays behind the sliding driver.
        for _ in range(30):
            self.t += s.TICK; d.mx, d.mz, d.last_input = 0., 1., self.t; self.r.tick(self.t, s.TICK)
        self.assertGreater(d.z, rz + 2.5)
        self.assertAlmostEqual(math.hypot(self.p.x - d.x, self.p.z - d.z), s.RIDE['back'], places=3); self.assertLess(self.p.z, d.z)
        # The driver gets off: the passenger hops off onto free ground.
        d.last_action = -100.; self.assertTrue(self.r.toggle_sled(d, self.t)); self.r.tick(self.t + s.TICK, s.TICK)
        self.assertEqual(self.p.ride, ''); self.assertFalse(s.blocked(self.p.x, self.p.z))
        # Jumping off works too, and nobody rides during a contest.
        d.sled = True; self.p.x, self.p.z, self.p.last_action = d.x + 1, d.z, -100.; self.r.action(self.p, 'interact'); self.assertEqual(self.p.ride, d.id)
        self.r.action(self.p, 'jump'); self.assertEqual(self.p.ride, '')
        self.p.x, self.p.z, self.p.last_action = d.x + 1, d.z, -100.; self.r.phase = 'contest'; self.r.action(self.p, 'interact'); self.assertEqual(self.p.ride, '')

    def test_ice_patches_lie_on_paths_and_keep_you_sliding(self):
        for x, z, rx, rz in s.ICE_PATCHES:
            self.assertTrue(s.on_path(x, z) and s.on_patch(x, z) and not s.on_patch(x + rx + .1, z) and not s.blocked(x, z))
        x, z, rx, rz = s.ICE_PATCHES[0]
        orig = s.random.random
        try:
            s.random.random = lambda: 1.
            self.p.x, self.p.z = x, z + rz - .3; self.walk(.3, mz=-1.)
            self.walk(.25)
            self.assertLess(self.p.slide_z, -1., 'still sliding without input'); start = self.p.z
            self.p.x, self.p.z, self.p.slide_x, self.p.slide_z = 0., 30., 0., 0.; self.walk(.3, mz=-1.); self.walk(.25)
            self.assertEqual(self.p.slide_z, 0., 'normal snow stops at once')
            # Running elves can slip and fall over for a moment.
            s.random.random = lambda: 0.
            self.p.x, self.p.z, self.p.slide_x, self.p.slide_z = x, z + rz - .2, 0., -9.; self.walk(.1, mz=-1., run=True)
            self.assertGreater(self.p.knock_until, self.t); self.assertEqual(self.p.stats.get('slips'), 1); self.assertIn('slip', [e[1] for e in self.r.sfx])
        finally:
            s.random.random = orig

    def test_cannon_fires_a_fan_once_per_cooldown_in_free_time(self):
        cx, cz = s.CANNON['pos']
        self.assertTrue(s.blocked(cx, cz)); self.assertIn('cannon', [q[6] for q in s.WORLD['props']])
        self.p.x, self.p.z, self.p.a, self.p.last_action = cx + 1.6, cz, math.pi / 2, -100.
        self.r.action(self.p, 'interact')
        balls = [q for q in self.r.projectiles if q[1] == self.p.id]
        self.assertEqual(len(balls), s.CANNON['balls']); self.assertTrue(all(q[5] > 0 for q in balls), 'flying where the elf looks')
        self.assertEqual(self.r.snapshot(self.t)['cannon'][0], round(math.pi / 2, 2))
        self.p.last_action = -100.; self.r.action(self.p, 'interact'); self.assertEqual(len(self.r.projectiles), len(balls), 'reloading')
        self.r.cannon_at -= s.CANNON['cooldown']; self.r.phase = 'contest'; self.p.last_action = -100.; self.r.action(self.p, 'interact')
        self.assertEqual(len(self.r.projectiles), len(balls), 'no cannon in a contest'); self.assertIsNone(self.r.snapshot(self.t)['cannon'])


class Snowfight2(unittest.TestCase):
    """rc.18 package B: power-ups and König der Burg in the snowball fight."""
    def setUp(self):
        self.p = s.Player('A', None, WS()); self.r = s.Room('ABCDE', self.p, 30); self.t = s.now(); self.r.props = []
        self.r.game = 'snowballs'; self.r.phase = 'contest'; self.r.reset_snowfight(self.t)

    def add(self, x, z, team=''):
        q = s.Player('B', None, WS()); q.x, q.z, q.team = x, z, team; self.r.players[q.id] = q; return q

    def test_powerups_spawn_on_free_snow_and_are_picked_up(self):
        self.r.next_powerup = 0.
        for i in range(10): self.r.powerups_tick(self.t + i * s.POWERUPS['every'])
        self.assertEqual(len(self.r.powerups), s.POWERUPS['max'])
        for _, x, z, kind, _ in self.r.powerups:
            self.assertIn(kind, s.POWERUPS['kinds']); self.assertFalse(s.blocked(x, z, .9)); self.assertFalse(s.indoors(x, z))
        # Old ones melt after `life` seconds.
        self.assertTrue(all(self.t + 9 * s.POWERUPS['every'] < q[4] + s.POWERUPS['life'] for q in self.r.powerups))
        q = self.r.powerups[-1]; self.p.x, self.p.z = q[1] + .5, q[2]; tt = q[4] + .1
        self.r.powerups_tick(tt)
        self.assertEqual(self.p.power, q[3]); self.assertEqual(self.p.power_left, s.POWERUPS['charges'][q[3]]); self.assertNotIn(q, self.r.powerups)
        self.assertEqual(self.p.data(tt)[29:31], [q[3], s.POWERUPS['charges'][q[3]]])
        self.assertIn('powerup', [e[1] for e in self.r.sfx]); self.assertEqual(self.r.snapshot(tt)['powerups'], [q[:4] for q in self.r.powerups])
        # Unused power-ups run out.
        self.r.powerups_tick(tt + s.POWERUPS['hold'] + 1); self.assertEqual(self.p.power, '')

    def throw(self, q=None):
        q = q or self.p; q.last_shot = -100.; before = self.r.shots; self.r.action(q, 'throw'); return self.r.projectiles[-(self.r.shots - before):] if self.r.shots > before else []

    def test_giant_and_triple_throws(self):
        self.p.x, self.p.z, self.p.a = 0., 30., 0.
        self.p.power, self.p.power_left, self.p.power_until = 'giant', 2, s.now() + 20
        shots = self.throw(); self.assertEqual([q[8] for q in shots], ['giant']); self.assertEqual(self.p.power_left, 1)
        self.throw(); self.assertEqual(self.p.power, ''); self.assertEqual([q[8] for q in self.throw()], ['snowball'])
        self.p.power, self.p.power_left, self.p.power_until = 'triple', 5, s.now() + 20
        self.assertEqual(len(self.throw()), 3); self.assertEqual(self.p.power_left, 4)
        # Outside the snowball fight the power-up does nothing.
        self.r.game = 'tree'; self.assertEqual(len(self.throw()), 1); self.assertEqual(self.p.power_left, 4)

    def hit(self, item):
        target = self.add(0., 33.)
        self.p.x, self.p.z, self.p.a, self.p.raw = 0., 30., 0., 0
        self.r.projectiles = [[1, self.p.id, 0., 32.2, 1.15, 0., 21., 2.1, item, 0]]
        for _ in range(4): self.t += s.TICK; self.r.tick(self.t, s.TICK)
        return target

    def test_giant_hits_push_harder_and_score_more(self):
        a = self.hit('snowball'); push, points = a.kz, self.p.raw
        self.r.players.pop(a.id); b = self.hit('giant')
        self.assertGreater(b.kz, push * 1.5); self.assertEqual(self.p.raw, points + s.POWERUPS['giantBonus'])

    def test_schutzmuetze_catches_two_hits(self):
        target = self.add(0., 33.); target.power, target.power_left, target.power_until = 'hat', 2, s.now() + 20
        for n in (1, 0):
            self.p.x, self.p.z, self.p.raw = 0., 30., 0
            self.r.projectiles = [[1, self.p.id, 0., 32.2, 1.15, 0., 21., 2.1, 'snowball', 0]]
            for _ in range(4): self.t += s.TICK; self.r.tick(self.t, s.TICK)
            self.assertEqual(self.p.raw, 0); self.assertEqual(target.power_left, n); self.assertLess(abs(target.kz), .01)
        self.assertEqual(target.power, ''); self.assertEqual([e[1] for e in self.r.sfx].count('shield'), 2)

    def test_targets_never_all_fold_away_at_once_and_keep_out_of_the_castle(self):
        cx, cz = s.CASTLE['pos']
        # Irregular ticks over two minutes, as on a busy server: the rhythms drift, the rule holds,
        # and every target still moves on regularly.
        for seed in range(8):
            random.seed(seed); self.r.targets = []; self.r.fill_targets(self.t); first = {q[0] for q in self.r.targets}
            tt = self.t; moved = 0
            for k in range(1200):
                tt += random.uniform(.05, .15); before = {q[0] for q in self.r.targets}; self.r.targets_tick(tt)
                moved += len(before - {q[0] for q in self.r.targets})
                with self.subTest(seed=seed, at=k):
                    self.assertGreaterEqual(sum(1 for q in self.r.targets if not tt < q[4]), len(self.r.targets) // 2)
            self.assertFalse(first & {q[0] for q in self.r.targets}, 'every target moved on')
            self.assertGreaterEqual(moved, len(first) * int((tt - self.t) / (s.SNOWFIGHT['life'] + 1.5)), 'they keep their rhythm')
            for q in self.r.targets: self.assertGreater(math.hypot(q[1] - cx, q[2] - cz), s.CASTLE['radius'] + .99)

    def test_koenig_der_burg_scores_the_team_with_the_most_elves_inside(self):
        cx, cz = s.CASTLE['pos']; self.r.teams = ['red', 'blue']; self.p.team = 'blue'; self.p.x, self.p.z = 30., 30.
        r1, r2, b1 = self.add(cx + 1, cz, 'red'), self.add(cx - 1, cz, 'red'), self.add(cx, cz + 1, 'blue')
        self.r.castle_tick(self.t + 1)
        self.assertEqual(self.r.castle_team, 'red'); self.assertEqual((r1.raw, r2.raw, b1.raw), (s.CASTLE['points'],) * 2 + (0,))
        self.assertIn('erobern die Burg', self.r.events[-1]); self.assertEqual(self.r.snapshot(self.t + 1)['castle'][0], 'red')
        # A tie leaves the castle without a holder; the next second counts again.
        self.p.x, self.p.z = cx, cz - 1; self.r.castle_tick(self.t + 2); self.assertEqual(self.r.castle_team, ''); self.assertEqual(r1.raw, s.CASTLE['points'])
        self.r.castle_tick(self.t + 2.5); self.assertEqual(self.p.raw, 0, 'once per second')
        # Without teams there is no castle.
        self.r.teams = []; self.assertIsNone(self.r.snapshot(self.t)['castle'])
        self.assertTrue(math.hypot(cx, cz) > 8 and not s.blocked(cx, cz, s.CASTLE['radius'] * .5))


class BonusEvents(unittest.TestCase):
    """rc.18 package D: Goldene Minute, Schneesturm and Bescherung in the middle of a discipline."""
    B = s.BONUS

    def setUp(self):
        self.p = s.Player('A', None, WS()); self.r = s.Room('ABCDE', self.p, 30); self.t = s.now(); self.r.props = []
        self.r.phase = 'contest'; self.r.game = 'tree'

    def start(self, kind, game='tree'):
        self.r.game = game; self.r.start_bonus(kind, self.t); self.r.bonus_tick(self.t); return self.r.bonus

    def test_one_event_in_the_middle_of_the_discipline_and_never_in_the_quiz(self):
        span = (s.CONTEST_END_US - s.STRETCH_US - s.FREE_US) / s.CLOCK_SCALE; lo, hi = self.B['window']; seen = set()
        for seed in range(120):
            random.seed(seed); game = s.GAMES[seed % len(s.GAMES)]; self.r.game = game; self.r.schedule_bonus(self.t); b = self.r.bonus
            if b is None: continue
            seen.add(b['kind'])
            with self.subTest(seed=seed, game=game, kind=b['kind']):
                self.assertIn(game, self.B[b['kind']]['games']); self.assertNotEqual(game, 'quiz')
                self.assertTrue(self.t + lo * span - 1e-6 <= b['at'] <= self.t + hi * span + 1e-6)
                self.assertLessEqual(b['until'], self.t + span, 'over before the final stretch')
                self.assertFalse(b['started']); self.assertIsNone(self.r.bonus_data(self.t))
        self.assertEqual(seen, set(s.BONUS_KINDS))
        for game in s.GAMES: self.assertEqual(any(game in self.B[k]['games'] for k in s.BONUS_KINDS), game != 'quiz', game)

    def test_goldene_minute_doubles_points_until_it_ends(self):
        b = self.start('golden'); self.assertIn('Goldene Minute', self.r.events[-1]); self.assertIn('golden', [e[1] for e in self.r.sfx])
        self.r.gain(self.p, 5); self.assertEqual(self.p.raw, 10)
        self.r.stretch = True; self.r.gain(self.p, 5); self.assertEqual(self.p.raw, 20, 'never ×4'); self.r.stretch = False
        self.r.gain(self.p, 5, double=False); self.assertEqual(self.p.raw, 20 + 5, 'an explicit override still wins')
        self.assertEqual(self.r.bonus_data(self.t)[:2], ['golden', round(b['until'] - self.t, 1)])
        self.r.bonus_tick(b['until']); self.assertIsNone(self.r.bonus); self.assertIn('vorbei', self.r.events[-1])
        self.r.gain(self.p, 5); self.assertEqual(self.p.raw, 30)

    def shot(self):
        self.r.projectiles = [[1, 'X', 0., 20., 1.2, 0., 18., 1.2, 'snowball', 0]]
        for _ in range(8): self.t += s.TICK; self.r.tick(self.t, s.TICK)
        return self.r.projectiles[0] if self.r.projectiles else None

    def test_schneesturm_drifts_snowballs_with_the_wind(self):
        calm = self.shot(); self.assertAlmostEqual(calm[2], 0.)
        b = self.start('storm'); b['wind'] = math.pi / 2; b['until'] = self.t + 60
        windy = self.shot(); self.assertGreater(windy[2], .3, 'pushed towards +x'); self.assertLess(abs(windy[3] - calm[3]), .2)
        self.assertEqual(self.r.bonus_data(self.t)[0], 'storm'); self.assertAlmostEqual(self.r.bonus_data(self.t)[2], round(math.pi / 2, 2))

    def test_bescherung_gifts_fall_along_the_flight_and_score_when_landed(self):
        S, F = self.B['santa'], self.B['flight']
        b = self.start('santa'); gifts = self.r.bonus_gifts
        self.assertEqual(self.r.santa_flight, self.t); self.assertTrue(self.r.santa_flying(self.t + 1)); self.assertIn('Bescherung', self.r.events[-1])
        self.assertTrue(S['gifts'][0] - 2 <= len(gifts) <= S['gifts'][1])
        for _, x, z, kind, drop, land in gifts:
            self.assertIn(kind, ('gift', 'gold')); self.assertFalse(s.blocked(x, z, .7)); self.assertFalse(s.indoors(x, z))
            self.assertAlmostEqual(land - drop, S['fall']); self.assertTrue(S['drop'][0] - .11 <= drop - self.t <= S['drop'][1] + .11)
            k = drop - self.t - F['drop']; fx, fz = F['dir'][0] * F['speed'] * k, F['z'] + F['dir'][1] * F['speed'] * k
            self.assertLessEqual(math.hypot(x - fx, z - fz), S['scatter'] + .01, 'under the sleigh path')
        for i, a in enumerate(gifts):
            for b2 in gifts[i + 1:]: self.assertGreater(math.hypot(a[1] - b2[1], a[2] - b2[2]), 2., 'one gift per grab')
        self.assertEqual(self.r.snapshot(self.t)['bonusGifts'], [], 'still in the sleigh')
        g = gifts[0]; self.p.x, self.p.z = g[1], g[2]
        self.r.bonus_tick(g[5] - .05); self.assertEqual(self.p.raw, 0, 'not before it lands')
        self.assertEqual([q[0] for q in self.r.snapshot(g[5] - .05)['bonusGifts']][:1], [g[0]])
        self.r.bonus_tick(g[5]); self.assertEqual(self.p.raw, S['points'][g[3]]); self.assertEqual(self.p.stats.get('santa'), 1); self.assertNotIn(g, self.r.bonus_gifts)
        self.r.bonus_tick(b['until']); self.assertIsNone(self.r.bonus); self.assertEqual(self.r.bonus_gifts, [])

    def test_pause_keeps_the_event_time_and_results_clear_it(self):
        b = self.start('santa'); at, until, gifts = b['at'], b['until'], [g[:] for g in self.r.bonus_gifts]
        self.r._started_us = s.clock_us(self.t) - s.FREE_US - 1_000_000; self.r._round_end_us = s.clock_us(self.t) + 10_000_000
        self.r.paused_at = self.t; self.r.resume(self.t + 30)
        self.assertAlmostEqual(self.r.bonus['until'], until + 30); self.assertAlmostEqual(self.r.santa_flight, self.t + 30)
        self.assertAlmostEqual(self.r.bonus_gifts[0][5], gifts[0][5] + 30)
        self.r.end_bonus(self.t, quiet=True); self.assertIsNone(self.r.bonus); self.assertEqual(self.r.bonus_gifts, [])
        self.start('golden'); self.r.phase = 'results'; self.assertIsNone(self.r.bonus_data(self.t)); self.assertFalse(self.r.bonus_on('golden'))


class CompactSnapshots(unittest.TestCase):
    """rc.18 package E: name and look of a player only when they change, after a join and every few seconds."""
    def setUp(self):
        self.p = s.Player('Anna', None, WS()); self.r = s.Room('ABCDE', self.p, 30); self.t = s.now()
        self.q = s.Player('Bert', None, WS()); self.r.players[self.q.id] = self.q

    def rows(self, t): return self.r.compact_rows(self.r.snapshot(t)['p'], t)

    def test_full_first_then_null_then_on_change_and_every_few_seconds(self):
        full = self.rows(self.t); self.assertTrue(all(all(isinstance(q[i], str) and q[i] for i in s.ROSTER_FIELDS) for q in full))
        self.assertEqual(full, self.r.snapshot(self.t)['p'], 'a full roster is the plain snapshot')
        lean = self.rows(self.t + .1)
        for q in lean: self.assertEqual([q[i] for i in s.ROSTER_FIELDS], [0] * 5); self.assertIsNotNone(q[3])
        self.p.outfit = 'party' if self.p.outfit != 'party' else 'classic'
        rows = {q[0]: q for q in self.rows(self.t + .2)}
        self.assertEqual(rows[self.p.id][20], self.p.outfit); self.assertEqual(rows[self.p.id][1], 'Anna'); self.assertEqual(rows[self.q.id][1], 0)
        # A newcomer's row is complete; everybody gets the full roster after a join or resume.
        c = s.Player('Carla', None, WS()); self.r.players[c.id] = c
        rows = {q[0]: q for q in self.rows(self.t + .3)}; self.assertEqual(rows[c.id][1], 'Carla'); self.assertEqual(rows[self.q.id][1], 0)
        self.r.roster_full = True; self.assertTrue(all(q[1] for q in self.rows(self.t + .4)))
        self.assertEqual(self.rows(self.t + .5)[0][1], 0)
        self.assertTrue(all(q[1] for q in self.rows(self.t + .4 + s.ROSTER_EVERY)), 'periodic full roster')
        # The snapshot itself (used by tests and the final) stays complete.
        self.assertTrue(all(q[1] for q in self.r.snapshot(self.t + 1)['p']))

    def test_wiring_join_broadcast_and_ci(self):
        src = (ROOT / 'server.py').read_text(encoding='utf-8')
        self.assertIn("timeout_task.cancel(); room.roster_full=True", src)
        self.assertIn("state['p']=r.compact_rows(state['p'],t)", src)
        self.assertEqual(s.ROSTER_FIELDS, (1, 2, 11, 12, 20)); self.assertLessEqual(s.ROSTER_EVERY, 5)
        wf = (ROOT / '.github/workflows/docker.yml').read_text(encoding='utf-8')
        self.assertIn('- run: python tests/party_load.py', wf); self.assertIn('python tests/load_test.py --url http://127.0.0.1:8080 --seconds 30', wf)
        load = (ROOT / 'tests/load_test.py').read_text(encoding='utf-8')
        self.assertIn("assert roster[0]>0 and roster[1]>=max(1,int(seconds/3)-1),roster", load)


class ClientMirrors(unittest.TestCase):
    def test_client_seat_and_stall_tables(self):
        motion = (ROOT / 'public/motion.js').read_text(encoding='utf-8')
        self.assertIn('benchSouth:0', motion)
        market = (ROOT / 'public/market.js').read_text(encoding='utf-8')
        self.assertIn("WORLD.rooms?.treats", market)
        self.assertEqual(s.ROOM_STALLS, [tuple(q) for q in s.WORLD['rooms']['treats']])


if __name__ == '__main__':
    unittest.main()
