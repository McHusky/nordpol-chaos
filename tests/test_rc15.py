"""rc.15 regression tests: the ice rink ("Eisbahn": snow bollards, comets, star chains), the
treasure hunt ("Schatzkarte": chests with clues and a shrinking search circle) and the run
("Hürdenlauf": hurdles, stumbling, lap times and the room record).

Every time is an explicit deadline relative to the round start, never now(): the clock
boundary harness pins server.now() to adversarial constants (tests/clock_boundaries.py)."""
import json, math, random, unittest
from pathlib import Path
import server as s

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = json.loads((ROOT / 'public/world-layout.json').read_text(encoding='utf-8'))
IR, TR, HU = s.ICERINK, s.TREASURE, s.HURDLES


class WS:
    closed = False


def room(n=2, game='ice'):
    """A room in the contest of `game` with n online players."""
    players = [s.Player(f'P{i}', None, WS()) for i in range(n)]
    r = s.Room('ABCDE', players[0], 30)
    for p in players[1:]:
        r.players[p.id] = p
    r.mode = 'custom'; r.playlist = [game]; r.start(30)
    r.update_phase(contest_start(r))
    assert (r.phase, r.game) == ('contest', game)
    return r, players


def contest_start(r):
    return r.started + s.FREE_US / s.CLOCK_SCALE + .01


def free(x, z, margin=.45):
    return not s.blocked(x, z, margin) and not s.indoors(x, z)


class Numbers(unittest.TestCase):
    def test_numbers_come_from_the_world_layout(self):
        self.assertEqual(IR, LAYOUT['icerink'])
        self.assertEqual(TR, LAYOUT['treasure'])
        self.assertEqual(HU, LAYOUT['hurdles'])

    def test_the_rink_matches_the_old_ice_station(self):
        x, z, r = s.STATIONS['ice']
        self.assertEqual(IR['center'], [x, z])
        self.assertEqual(IR['radius'], r)
        self.assertEqual(IR['star'], 5)
        self.assertEqual(TR['star'], 10)

    def test_bollards_stand_on_the_rink_with_lanes_between_them(self):
        cx, cz = IR['center']
        for i, (x, z, r) in enumerate(IR['bumpers']):
            self.assertLess(math.hypot(x - cx, z - cz) + r, IR['radius'] - 4, (x, z))
            for (x2, z2, r2) in IR['bumpers'][i + 1:]:
                self.assertGreater(math.hypot(x - x2, z - z2) - r - r2, 3.5, 'elves fit between two bollards')

    def test_points_and_chain(self):
        self.assertEqual(s.chain_points(5, 1), 5)
        self.assertEqual(s.chain_points(5, 2), 5 + IR['chainStep'])
        self.assertEqual(s.chain_points(IR['cometPoints'], 99), IR['cometPoints'] + IR['chainStep'] * (IR['chainMax'] - 1))
        self.assertEqual(s.chain_points(5, 0), 5)

    def test_every_treasure_spot_has_room_for_a_chest(self):
        spots = TR['spots']
        self.assertGreaterEqual(len(spots), TR['maxChests'] + 3)
        self.assertEqual(len({c for *_, c in spots}), len(spots), 'clues are unique')
        for x, z, clue in spots:
            with self.subTest(clue=clue):
                self.assertTrue(clue and clue[0].isupper())
                cells = [(x + i * .5, z + j * .5) for i in range(-9, 10) for j in range(-9, 10) if math.hypot(i * .5, j * .5) <= TR['spread']]
                ok = [c for c in cells if s.BOUNDS[0] + 2 < c[0] < s.BOUNDS[1] - 2 and s.BOUNDS[2] + 2 < c[1] < s.BOUNDS[3] - 2 and free(*c, 1.)]
                self.assertGreater(len(ok), len(cells) // 2)
                self.assertLess(abs(z), 53, 'spots stay in the village')

    def test_search_circle_shrinks_until_the_reveal(self):
        a, b = TR['zone']
        self.assertEqual(s.zone_radius(0), a)
        self.assertEqual(s.zone_radius(TR['reveal']), b)
        self.assertEqual(s.zone_radius(TR['reveal'] * 3), b)
        self.assertAlmostEqual(s.zone_radius(TR['reveal'] / 2), (a + b) / 2)
        self.assertGreater(a, b)

    def test_one_free_hurdle_per_leg_with_room_to_jump(self):
        legs = [h[3] for h in HU['list']]
        self.assertEqual(sorted(legs), list(range(len(s.RACE))))
        for x, z, yaw, leg in HU['list']:
            with self.subTest(leg=leg):
                ux, uz = math.sin(yaw), math.cos(yaw)
                for k in range(-10, 11):
                    for d in (-4, -2, 0, 2, 4):
                        px = x + uz * HU['width'] / 2 * k / 10 + ux * d; pz = z - ux * HU['width'] / 2 * k / 10 + uz * d
                        self.assertTrue(free(px, pz, .45), (round(px, 2), round(pz, 2)))
                a, b = s.RACE[leg], s.RACE[(leg + 1) % len(s.RACE)]
                self.assertGreater(math.hypot(x - a[0], z - a[1]), 6)
                self.assertGreater(math.hypot(x - b[0], z - b[1]), 6)
                # The next checkpoint lies ahead in running direction.
                self.assertGreater((b[0] - x) * ux + (b[1] - z) * uz, 5)

    def test_a_clean_jump_clears_the_bar(self):
        # A standing jump (5.5 m/s up, gravity 15) peaks at about 1 m, well above `clear`.
        self.assertLess(HU['clear'], HU['height'])
        self.assertGreater(5.5 ** 2 / 30, HU['height'] + .3)

    def test_new_awards(self):
        rows = {row[0]: row for row in s.AWARDS}
        self.assertEqual(rows['comets'][1:3], ('☄️', 'Kometenfänger'))
        self.assertEqual(rows['chests'][1:3], ('🗝️', 'Schatzjäger'))
        self.assertEqual(rows['runlap'], ('runlap', '⏱️', 'Schnellste Laufrunde', 'min', '{:.1f} s', '{:.1f} s'))
        self.assertEqual(rows['hurdles'][1:4], ('🚧', 'Hürdenkönig', 'max'))
        r, (a, b) = room(2, 'race')
        a.stats = {'runlap': 41.25, 'hurdles': 7, 'comets': 1}; b.stats = {'runlap': 38.5, 'chests': 2}
        by = {row[1]: row for row in r.compute_awards()}
        self.assertEqual(by['Schnellste Laufrunde'][2:], [['P1'], '38,5 s'])
        self.assertEqual(by['Hürdenkönig'][2:], [['P0'], '7 Hürden'])
        self.assertEqual(by['Kometenfänger'][2:], [['P0'], '1 Komet'])
        self.assertEqual(by['Schatzjäger'][2:], [['P1'], '2 Schatztruhen'])


class Ice(unittest.TestCase):
    def setUp(self):
        random.seed(15)
        self.r, self.ps = room(3, 'ice')
        self.t0 = contest_start(self.r)

    def test_on_ice(self):
        cx, cz = IR['center']; R = IR['radius']
        self.assertTrue(s.on_ice(cx, cz + R - .01))
        self.assertFalse(s.on_ice(cx, cz + R))
        self.assertFalse(s.on_ice(cx, cz, .2))

    def test_stars_lie_on_the_rink_and_off_the_bollards(self):
        r = self.r
        for i in range(400):
            _, x, z = r.new_star(i)
            self.assertTrue(s.on_ice(x, z))
            for bx, bz, br in IR['bumpers']:
                self.assertGreater(math.hypot(x - bx, z - bz), br + .79)

    def test_comets_scale_with_the_players(self):
        r = self.r
        self.assertEqual(len(r.comets), 1)
        self.assertEqual(r.comet_count(), 1)
        for i in range(40):
            p = s.Player(f'X{i}', None, WS()); r.players[p.id] = p
        self.assertEqual(r.comet_count(), IR['maxComets'])
        r.comets_tick(self.t0 + 1, .05)
        self.assertEqual(len(r.comets), IR['maxComets'])

    def test_comet_glides_inside_the_rink_at_constant_speed(self):
        cx, cz = IR['center']; c = (cx + 3, cz - 2, 3.1, 3.2); v = math.hypot(3.1, 3.2)
        for _ in range(4000):
            c = s.comet_step(*c, .05)
            self.assertLessEqual(math.hypot(c[0] - cx, c[1] - cz), IR['radius'] - 1 + 1e-6)
            self.assertAlmostEqual(math.hypot(c[2], c[3]), v, places=6)
            for bx, bz, br in IR['bumpers']:
                self.assertGreaterEqual(math.hypot(c[0] - bx, c[1] - bz), br + .5 - 1e-6)

    def test_comet_bounces_off_the_edge(self):
        cx, cz = IR['center']; lim = IR['radius'] - 1
        x, z, vx, vz = s.comet_step(cx + lim - .05, cz + 1e-9, 4, 0, .05)
        self.assertLess(vx, 0)
        self.assertAlmostEqual(math.hypot(x - cx, z - cz), lim)

    def test_catching_a_comet_scores_and_it_returns_later(self):
        r, (a, b, _) = self.r, self.ps
        c = r.comets[0]; t = self.t0 + 1
        a.x, a.z = c[1] + IR['cometReach'] - .01, c[2]
        self.assertTrue(r.catch_comet(a, t))
        self.assertEqual(a.raw, IR['cometPoints'])
        self.assertEqual(a.stats.get('comets'), 1)
        self.assertNotIn(c, r.comets)
        new = r.comets[0]
        self.assertAlmostEqual(new[5], t + IR['cometRespawn'])
        self.assertEqual(r.sfx[-1][1], 'comet')
        # Hidden until it is back: not catchable, not in the snapshot, still gliding afterwards.
        b.x, b.z = new[1], new[2]
        self.assertFalse(r.catch_comet(b, t + IR['cometRespawn'] - 1e-3))
        self.assertEqual(r.snapshot(t + 1)['comets'], [])
        self.assertTrue(r.catch_comet(b, t + IR['cometRespawn']))

    def test_a_comet_just_out_of_reach_stays(self):
        r, (a, *_) = self.r, self.ps
        c = r.comets[0]
        a.x, a.z = c[1] + IR['cometReach'] + .01, c[2]
        self.assertFalse(r.catch_comet(a, self.t0 + 1))
        self.assertEqual(a.raw, 0)

    def test_chain_deadline_and_cap(self):
        r, (a, *_) = self.r, self.ps; t = self.t0 + 1
        self.assertEqual(r.ice_points(a, t, 5), 5)
        self.assertEqual(r.ice_points(a, t + IR['chain'] - 1e-3, 5), 5 + IR['chainStep'])
        # Exactly at the deadline the chain is broken.
        t2 = t + IR['chain'] - 1e-3
        self.assertEqual(r.ice_points(a, t2 + IR['chain'], 5), 5)
        self.assertEqual(a.chain, 1)
        t3 = t2 + IR['chain']
        for i in range(10):
            pts = r.ice_points(a, t3 + i, IR['cometPoints'])
        self.assertEqual(a.chain, IR['chainMax'])
        self.assertEqual(pts, s.chain_points(IR['cometPoints'], IR['chainMax']))

    def test_stars_extend_the_chain_through_interact(self):
        r, (a, *_) = self.r, self.ps
        r.comets = []
        for i in range(3):
            q = r.stars[i]; a.x, a.z, a.last_action = q[1], q[2], -100.
            r.action(a, 'interact')
        self.assertEqual(a.stats.get('stars'), 3)
        self.assertEqual(a.raw, 5 + 7 + 9)

    def test_final_stretch_doubles_comets(self):
        r, (a, *_) = self.r, self.ps
        r.stretch = True; c = r.comets[0]; a.x, a.z = c[1], c[2]
        r.catch_comet(a, self.t0 + 1)
        self.assertEqual(a.raw, 2 * IR['cometPoints'])

    def test_progress_shows_running_chains_only(self):
        r, (a, b, _) = self.r, self.ps; t = self.t0 + 1
        r.ice_points(a, t, 5); r.ice_points(a, t + 1, 5)
        self.assertEqual(r.progress_data(t + 1.5), {a.id: [2, round(IR['chain'] - .5, 1)]})
        self.assertEqual(r.progress_data(t + 1 + IR['chain']), {})

    def test_sliding_elf_bounces_off_a_bollard(self):
        r, (a, *_) = self.r, self.ps
        bx, bz, br = IR['bumpers'][0]; t = self.t0 + 1
        for q in r.players.values(): q.x, q.z = -40., -45.
        a.x, a.z = bx - br - .5, bz; a.slide_x, a.slide_z = 8., 0.; a.mx, a.mz, a.last_input = 1., 0., t
        r.tick(t, .05)
        self.assertGreaterEqual(math.hypot(a.x - bx, a.z - bz), br + .45 - 1e-9)
        self.assertLess(a.slide_x, 0, 'reflected')
        self.assertEqual([e[1] for e in r.sfx if e[1] == 'bump'], ['bump'])
        # A second bump right away stays silent (cooldown), later it sounds again.
        a.x, a.slide_x = bx - br - .5, 8.; r.tick(t + .1, .05)
        self.assertEqual(sum(e[1] == 'bump' for e in r.sfx), 1)
        a.x, a.slide_x, a.last_input = bx - br - .5, 8., t + .3; r.tick(t + .3, .05)
        self.assertEqual(sum(e[1] == 'bump' for e in r.sfx), 2)

    def test_bollards_only_in_the_ice_contest(self):
        r, (a, *_) = room(2, 'race')
        bx, bz, br = IR['bumpers'][1]; t = contest_start(r) + 1
        a.x, a.z, a.mx, a.mz, a.last_input = bx, bz, 0., 0., t
        r.tick(t, .05)
        self.assertEqual((a.x, a.z), (bx, bz))

    def test_snapshot_and_cleanup(self):
        r = self.r; t = self.t0 + 1
        d = r.snapshot(t)
        self.assertEqual(len(d['comets']), 1)
        self.assertEqual(len(d['comets'][0]), 5)
        self.assertEqual(d['chests'], []); self.assertEqual(d['hurdles'], []); self.assertIsNone(d['runRecord'])
        json.dumps(d)
        r.update_phase(r.started + s.CONTEST_END_US / s.CLOCK_SCALE + .01)
        self.assertEqual(r.phase, 'results')
        self.assertEqual(r.comets, [])

    def test_pause_keeps_hidden_comets_and_chains(self):
        r, (a, *_) = self.r, self.ps; t = self.t0 + 1
        c = r.comets[0]; a.x, a.z = c[1], c[2]
        r.catch_comet(a, t); born = r.comets[0][5]; chain_at = a.chain_at
        r.pause(t + .5); r.resume(t + 10.5)
        self.assertAlmostEqual(r.comets[0][5], born + 10, places=5)
        self.assertAlmostEqual(a.chain_at, chain_at + 10, places=5)


class Hunt(unittest.TestCase):
    def setUp(self):
        random.seed(16)
        self.r, self.ps = room(2, 'hunt')
        self.t0 = contest_start(self.r)

    def test_chests_lie_near_their_landmark_inside_the_circle(self):
        r = self.r
        for i in range(200):
            r.chests = []
            for _ in range(TR['maxChests']):
                r.chests.append(r.new_chest(self.t0))
            self.assertEqual(len({c[6] for c in r.chests}), TR['maxChests'], 'one chest per landmark')
            for c in r.chests:
                sx, sz, _ = TR['spots'][c[6]]
                self.assertLessEqual(math.hypot(c[1] - sx, c[2] - sz), TR['spread'] + .01)
                self.assertTrue(free(c[1], c[2], 1.))
                self.assertLessEqual(math.hypot(c[1] - c[3], c[2] - c[4]), TR['zone'][1] * .6 + .02)

    def test_chests_scale_with_the_players(self):
        r = self.r
        self.assertEqual(len(r.chests), 1)
        for i in range(60):
            p = s.Player(f'X{i}', None, WS()); r.players[p.id] = p
        self.assertEqual(r.chest_count(), TR['maxChests'])
        r.tick(self.t0 + 1, .05)
        self.assertEqual(len(r.chests), TR['maxChests'])

    def test_opening_a_chest(self):
        r, (a, b) = self.r, self.ps
        c = r.chests[0]; t = self.t0 + 1
        a.x, a.z = c[1] + TR['reach'] - .02, c[2]
        if not s.clear_line(a.x, a.z, c[1], c[2]): a.x, a.z = c[1], c[2] + TR['reach'] - .02
        self.assertTrue(r.open_chest(a, t))
        self.assertEqual(a.raw, TR['points'])
        self.assertEqual(a.stats.get('chests'), 1)
        self.assertEqual(r.sfx[-1][1], 'chest')
        self.assertTrue(r.events[-1].startswith(f'🗝️ P0 hat einen Schatz gefunden: {TR["spots"][c[6]][2]}'))
        new = r.chests[0]
        self.assertNotEqual(new[6], c[6], 'the next chest hides at another landmark')
        self.assertAlmostEqual(new[5], t + 2)
        self.assertEqual(r.snapshot(t + 1)['chests'], [])
        b.x, b.z = new[1], new[2]
        self.assertFalse(r.open_chest(b, t + 2 - 1e-3))
        self.assertTrue(r.open_chest(b, t + 2))

    def test_out_of_reach_falls_back_to_stars(self):
        r, (a, b) = self.r, self.ps
        c = r.chests[0]
        a.x, a.z = c[1] + TR['reach'] + .02, c[2]
        self.assertFalse(r.open_chest(a, self.t0 + 1))
        q = r.stars[0]; b.x, b.z, b.last_action = q[1], q[2], -100.
        r.chests = []
        r.action(b, 'interact')
        self.assertEqual(b.raw, TR['star'])
        self.assertEqual(b.stats.get('stars'), 1)

    def test_snapshot_ages_the_chests(self):
        r = self.r; t = self.t0 + 7.3
        d = r.snapshot(t)
        c = r.chests[0]
        self.assertEqual(d['chests'], [[c[0], c[1], c[2], c[3], c[4], round(t - c[5], 1), c[6]]])
        self.assertEqual(d['comets'], [])
        json.dumps(d)

    def test_pause_keeps_the_search_time(self):
        r = self.r; born = r.chests[0][5]; t = self.t0 + 3
        r.pause(t); r.resume(t + 20)
        self.assertAlmostEqual(r.chests[0][5], born + 20, places=5)

    def test_results_clear_the_chests(self):
        r = self.r
        r.update_phase(r.started + s.CONTEST_END_US / s.CLOCK_SCALE + .01)
        self.assertEqual(r.chests, [])


class Hurdles(unittest.TestCase):
    def setUp(self):
        random.seed(17)
        self.r, self.ps = room(2, 'race')
        self.t0 = contest_start(self.r)
        for p in self.ps: p.x, p.z = -40., -45.

    def leg(self, p, k):
        p.checkpoint = (k + 1) % len(s.RACE) + len(s.RACE)  # second lap, next checkpoint k+1

    def cross(self, p, h, t, y=0., side=0.):
        """Run p across hurdle h within one tick (feet at height y)."""
        hx, hz, yaw, _ = h; ux, uz = math.sin(yaw), math.cos(yaw)
        p.x, p.z = hx - ux * .2 + uz * side, hz - uz * .2 - ux * side
        p.y, p.vy = y, 0.; p.mx, p.mz, p.run, p.last_input = ux, uz, True, t; p.slide_x = p.slide_z = 0.
        self.r.tick(t, .05)

    def test_crossing_geometry(self):
        h = HU['list'][0]; hx, hz, yaw, _ = h; ux, uz = math.sin(yaw), math.cos(yaw)
        self.assertTrue(s.hurdle_cross(h, hx - ux, hz - uz, hx + ux, hz + uz))
        self.assertTrue(s.hurdle_cross(h, hx - ux, hz - uz, hx, hz), 'reaching the line counts')
        self.assertFalse(s.hurdle_cross(h, hx + ux, hz + uz, hx - ux, hz - uz), 'backwards')
        w = HU['width'] / 2
        self.assertTrue(s.hurdle_cross(h, hx - ux + uz * (w - .01), hz - uz - ux * (w - .01), hx + ux + uz * (w - .01), hz + uz - ux * (w - .01)))
        self.assertFalse(s.hurdle_cross(h, hx - ux + uz * (w + .01), hz - uz - ux * (w + .01), hx + ux + uz * (w + .01), hz + uz - ux * (w + .01)))

    def test_a_clean_jump_scores_once_per_lap(self):
        r, (a, _) = self.r, self.ps
        h = HU['list'][2]; self.leg(a, 2); t = self.t0 + 1
        self.cross(a, h, t, y=HU['clear'])
        self.assertEqual(a.raw, HU['points'])
        self.assertEqual(a.stats.get('hurdles'), 1)
        self.assertEqual(r.sfx[-1][1], 'hop')
        self.assertLessEqual(a.knock_until, t)
        self.cross(a, h, t + .5, y=HU['clear'])
        self.assertEqual(a.raw, HU['points'], 'no second score in the same lap')
        a.checkpoint += len(s.RACE)
        self.cross(a, h, t + 1, y=HU['clear'])
        self.assertEqual(a.raw, 2 * HU['points'])

    def test_too_low_knocks_it_over(self):
        r, (a, b) = self.r, self.ps
        h = HU['list'][5]; self.leg(a, 5); self.leg(b, 5); t = self.t0 + 1
        self.cross(a, h, t, y=HU['clear'] - .01)
        self.assertEqual(a.raw, 0)
        self.assertAlmostEqual(a.knock_until, t + HU['stumble'])
        self.assertEqual(r.hurdles_down, {5: t})
        self.assertEqual(r.sfx[-1][1], 'hurdle')
        self.assertEqual(r.snapshot(t + 1)['hurdles'], [[5, 1.0]])
        # Lying down it counts for nobody; standing again it does.
        self.cross(b, h, t + HU['reset'] - .05, y=1.)
        self.assertEqual(b.raw, 0)
        self.assertNotIn(5, b.hurdle_mark)
        self.cross(b, h, t + HU['reset'], y=1.)
        self.assertEqual(b.raw, HU['points'])
        self.assertEqual(r.snapshot(t + HU['reset'])['hurdles'], [])

    def test_only_hurdles_of_the_current_leg_count(self):
        r, (a, _) = self.r, self.ps
        h = HU['list'][3]; self.leg(a, 4); t = self.t0 + 1
        self.cross(a, h, t, y=1.)
        self.assertEqual(a.raw, 0)
        self.assertEqual(r.hurdles_down, {})

    def test_beside_the_hurdle_is_free(self):
        r, (a, _) = self.r, self.ps
        h = HU['list'][0]; self.leg(a, 0)
        self.cross(a, h, self.t0 + 1, side=HU['width'] / 2 + .4)
        self.assertEqual((a.raw, r.hurdles_down), (0, {}))

    def test_the_first_lap_starts_with_the_contest_at_leg_seven(self):
        r, (a, _) = self.r, self.ps
        self.assertEqual(a.checkpoint, 0)
        h = next(q for q in HU['list'] if q[3] == len(s.RACE) - 1)
        self.cross(a, h, self.t0 + 1, y=1.)
        self.assertEqual(a.raw, HU['points'])

    def test_stretch_doubles_hurdle_points(self):
        r, (a, _) = self.r, self.ps
        h = HU['list'][1]; self.leg(a, 1)
        self.cross(a, h, r.started + (s.CONTEST_END_US - s.STRETCH_US) / s.CLOCK_SCALE + 1, y=1.)
        self.assertTrue(r.stretch)
        self.assertEqual(a.raw, 2 * HU['points'])

    def lap(self, p, t):
        p.checkpoint = (p.checkpoint // len(s.RACE)) * len(s.RACE) + len(s.RACE) - 1
        x, z = s.RACE[-1]; p.x, p.z = x, z
        self.assertTrue(self.r.race_checkpoint(p, t))

    def test_lap_times_and_the_room_record(self):
        r, (a, b) = self.r, self.ps; t = self.t0 + 10
        self.lap(a, t)
        self.assertIsNone(r.run_record, 'the first lap starts anywhere: no time')
        self.assertEqual(a.run_at, t)
        self.lap(a, t + 44.26)
        self.assertEqual(a.stats['runlap'], 44.3)
        self.assertEqual(r.run_record, ['P0', 44.3])
        self.assertEqual(r.events[-1], '⏱️ Neuer Rundenrekord: P0 · 44,3 s')
        self.lap(b, t); self.lap(b, t + 50)
        self.assertEqual(r.run_record, ['P0', 44.3], 'a slower lap is no record')
        self.assertEqual(b.run_best, 50.0)
        self.lap(a, t + 44.26 + 41)
        self.assertEqual((a.stats['runlap'], a.run_best, r.run_record), (41.0, 41.0, ['P0', 41.0]))
        self.assertEqual(r.progress_data(t + 90)[a.id], [a.checkpoint, round(t + 90 - a.run_at, 1), 41.0])
        self.assertEqual(r.progress_data(t + 90)[b.id][2], 50.0)
        d = r.snapshot(t + 90)
        self.assertEqual(d['runRecord'], ['P0', 41.0])
        json.dumps(d)

    def test_a_pause_does_not_count_into_the_lap(self):
        r, (a, _) = self.r, self.ps; t = self.t0 + 10
        self.lap(a, t)
        r.pause(t + 5); r.resume(t + 65)
        self.lap(a, t + 100)
        self.assertEqual(a.stats['runlap'], 40.0)

    def test_progress_before_the_first_full_lap(self):
        r, (a, _) = self.r, self.ps
        self.assertEqual(r.progress_data(self.t0 + 1)[a.id], [0, -1, 0.])

    def test_lap_state_resets_with_the_next_round(self):
        r, (a, _) = self.r, self.ps; t = self.t0 + 10
        self.lap(a, t); self.lap(a, t + 40); r.hurdles_down = {0: t}
        r.update_phase(r.started + s.ROUND_US / s.CLOCK_SCALE + .01)
        self.assertEqual((a.run_at, a.run_best, a.hurdle_mark, r.run_record, r.hurdles_down), (None, 0., {}, None, {}))
        self.assertEqual(a.stats['runlap'], 40.0, 'the party statistic stays')

    def test_results_keep_the_record_but_drop_fallen_hurdles(self):
        r, (a, _) = self.r, self.ps; t = self.t0 + 10
        self.lap(a, t); self.lap(a, t + 40); r.hurdles_down = {0: t}
        end = r.started + s.CONTEST_END_US / s.CLOCK_SCALE + .01
        r.update_phase(end)
        d = r.snapshot(end)
        self.assertEqual((d['runRecord'], d['hurdles'], r.hurdles_down), (['P0', 40.0], [], {}))


if __name__ == '__main__':
    unittest.main()
