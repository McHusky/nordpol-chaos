"""rc.12 regression tests: award ceremony (podium, beats, honours), star ratings in the final
and the rebuilt snowman discipline (rolling, stacking, decorating).

Every time is an explicit deadline relative to a fixed start, never now(): the clock
boundary harness pins server.now() to adversarial constants (tests/clock_boundaries.py)."""
import json, math, re, unittest
from pathlib import Path
import server as s

ROOT = Path(__file__).resolve().parents[1]


class WS:
    closed = False


class Closed:
    closed = True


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


def final(totals, offline=()):
    """A party stopped by the host with the given totals: the ceremony starts at t."""
    r, ps, t = contest(['tree'], len(totals))
    for p, v in zip(ps, totals):
        p.total = v
    for i in offline:
        ps[i].ws = Closed()
    r.stop(t)
    return r, ps, t


def steer(p, x, z, run=False, t=0.):
    d = math.hypot(x, z) or 1
    p.mx, p.mz, p.run, p.last_input = x / d, z / d, run, t


class Ceremony(unittest.TestCase):
    def test_stop_and_time_up_both_start_the_ceremony(self):
        r, ps, t = final([300, 200, 100])
        self.assertEqual((r.phase, r.ceremony_at), ('final', t))
        self.assertEqual(r.events[-2:], ['Partie beendet!', '🏆 Siegerehrung am Weihnachtsbaum! Alle Wichtel versammeln sich vor dem Podest.'])
        self.assertTrue(any(e[1] == 'jingle' for e in r.sfx))
        r, ps, _ = contest(['tree'])
        end = r.started + 30 * 60
        r.update_phase(end)
        self.assertEqual((r.phase, r.ceremony_at), ('final', end))
        self.assertIn('Die Weihnachtsolympiade ist vorbei!', r.events)

    def test_ceremony_event_comes_before_the_team_announcement(self):
        r, ps, t = contest(['tree'], 4)
        self.assertEqual(len(r.teams), 2)
        for p, v in zip(ps, (300, 200, 100, 50)):
            p.total = v
        r.team_points[ps[0].team] = 40
        r.stop(t)
        self.assertTrue(r.events[-2].startswith('🏆 Siegerehrung'), r.events)
        self.assertTrue(r.events[-1].startswith('🏆 Teamsieg'), r.events)

    def test_beats_fire_once_at_their_deadlines(self):
        r, ps, t = final([300, 200, 100, 0])
        ps[0].stats = {'hits': 4}
        r.final_awards = r.compute_awards()
        texts = {3: '🥉 Platz 3: P2 (100 Punkte)', 2: '🥈 Platz 2: P1 (200 Punkte)',
                 1: '🥇 Sieg: P0 mit 300 Punkten! Herzlichen Glückwunsch!',
                 'awards': '🎖️ Ehrungen: ❄️ Schneeball-Ass: P0', 'end': 'Danke fürs Mitspielen! Frohe Weihnachten! 🎄'}
        for beat, at in s.CEREMONY_BEATS:
            seq = r.event_seq
            r.ceremony_tick(r.ceremony_at + at - .001)
            self.assertNotIn(beat, r.ceremony_done)
            self.assertEqual(r.event_seq, seq)
            r.ceremony_tick(r.ceremony_at + at)
            self.assertIn(beat, r.ceremony_done)
            if beat in texts:
                self.assertEqual(r.events[-1], texts[beat])
            seq = r.event_seq
            r.ceremony_tick(r.ceremony_at + at)
            self.assertEqual(r.event_seq, seq, f'{beat} fired twice')
        self.assertEqual(r.ceremony_done, {b for b, _ in s.CEREMONY_BEATS})

    def test_a_late_tick_fires_the_missed_beats_in_order(self):
        r, ps, t = final([300, 200, 100])
        r.ceremony_tick(t + s.CEREMONY_SECONDS + 5)
        self.assertEqual(r.events[-4:], ['🥉 Platz 3: P2 (100 Punkte)', '🥈 Platz 2: P1 (200 Punkte)',
                                         '🥇 Sieg: P0 mit 300 Punkten! Herzlichen Glückwunsch!',
                                         'Danke fürs Mitspielen! Frohe Weihnachten! 🎄'])

    def test_winners_stand_on_their_steps_facing_the_audience(self):
        r, ps, t = final([300, 200, 100, 50])
        self.assertEqual(r.honours, [[1, ['P0'], 300], [2, ['P1'], 200], [3, ['P2'], 100]])
        self.assertEqual(r.podium, [[ps[0].id, 1], [ps[1].id, 2], [ps[2].id, 3]])
        for p, place in zip(ps, (1, 2, 3)):
            x, z, top = s.PODIUM_STEPS[place]
            self.assertEqual((p.x, p.z, p.y, p.a), (x, z, top, s.PODIUM_FACING))
            self.assertAlmostEqual(s.ground_height(x, z, top + .01), top)
            self.assertTrue(r.on_podium(p, t))
        self.assertFalse(r.on_podium(ps[3], t))
        self.assertEqual(ps[3].a, 0.)
        # The steps rise from 3rd to 1st and are solid but low enough to jump onto.
        tops = [s.PODIUM_STEPS[k][2] for k in (3, 2, 1)]
        self.assertEqual(tops, sorted(tops))
        self.assertEqual(s.JUMPABLE['podium'], 0.)
        self.assertTrue(s.blocked(*s.PODIUM_STEPS[1][:2]))

    def test_honours_hand_out_trophies_and_a_fanfare(self):
        r, ps, t = final([300, 200, 100])
        r.ceremony_tick(t + 10.5)
        self.assertEqual((ps[2].item, ps[1].item, ps[0].item), ('trophy3', 'trophy2', ''))
        r.ceremony_tick(t + 14)
        self.assertEqual((ps[0].item, ps[0].emote), ('trophy1', 'cheer'))
        fanfares = [e for e in r.sfx if e[1] == 'fanfare']
        self.assertEqual([(e[2], e[3]) for e in fanfares], [tuple(round(v, 2) for v in s.PODIUM_STEPS[k][:2]) for k in (3, 2, 1)])
        self.assertEqual(len([e for e in r.effects if -e[0] in {f[0] for f in fanfares}]), 3)

    def test_ties_share_a_place_with_competition_ranking(self):
        r, ps, t = final([500, 500, 300, 100])
        self.assertEqual(r.honours, [[1, ['P0', 'P1'], 500], [3, ['P2'], 300]])
        self.assertEqual(r.podium, [[ps[0].id, 1], [ps[1].id, 1], [ps[2].id, 3]])
        x, z, top = s.PODIUM_STEPS[1]
        self.assertEqual([(p.x, p.y) for p in ps[:2]], [(x - .3, top), (x + .3, top)])
        r.ceremony_tick(t + 7); seq = r.event_seq
        r.ceremony_tick(t + 10.5)
        self.assertEqual(r.event_seq, seq, 'no second place: no event')
        r.ceremony_tick(t + 14)
        self.assertEqual(r.events[-1], '🥇 Sieg: P0 & P1 mit 500 Punkten! Herzlichen Glückwunsch!')

    def test_at_most_two_elves_per_step_but_everybody_is_named(self):
        r, ps, t = final([400, 400, 400, 0])
        self.assertEqual(r.honours, [[1, ['P0', 'P1', 'P2'], 400]])
        self.assertEqual(r.podium, [[ps[0].id, 1], [ps[1].id, 1]])
        self.assertEqual((ps[2].x, ps[2].z), (0., s.PODIUM['audience']['z']))

    def test_offline_winners_are_named_but_not_placed(self):
        r, ps, t = final([300, 200, 100], offline=(0,))
        self.assertEqual(r.honours[0], [1, ['P0'], 300])
        self.assertEqual(r.podium, [[ps[1].id, 2], [ps[2].id, 3]])

    def test_no_points_no_podium(self):
        r, ps, t = final([0, 0, 0])
        self.assertEqual((r.honours, r.podium), ([], []))
        r.ceremony_tick(t + s.CEREMONY_SECONDS)
        self.assertEqual(r.events[-1], 'Danke fürs Mitspielen! Frohe Weihnachten! 🎄')
        self.assertFalse(any(e[1] == 'fanfare' for e in r.sfx))

    def test_a_hundred_elves_find_free_spots_in_front_of_the_podium(self):
        r, ps, t = final([1000 - i for i in range(100)])
        on = {pid for pid, _ in r.podium}
        self.assertEqual(len(on), 3)
        crowd = [p for p in ps if p.id not in on]
        a = s.PODIUM['audience']
        for p in crowd:
            self.assertFalse(s.blocked(p.x, p.z), (p.name, p.x, p.z))
            self.assertEqual((p.a, p.y), (0., 0.))
            self.assertLessEqual(p.z, a['z'] + 1e-9)
            self.assertTrue(s.BOUNDS[0] < p.x < s.BOUNDS[1] and s.BOUNDS[2] < p.z < s.BOUNDS[3])
        gaps = [math.hypot(p.x - q.x, p.z - q.z) for i, p in enumerate(crowd) for q in crowd[i + 1:]]
        self.assertGreaterEqual(min(gaps), min(a['spacing'], abs(a['row'])) - 1e-9)
        # The best placed stand in front, 4th place in the middle of the first row.
        self.assertEqual((ps[3].x, ps[3].z), (0., a['z']))
        zs = [p.z for p in crowd]
        self.assertEqual(zs, sorted(zs, reverse=True))

    def test_winners_are_frozen_until_the_ceremony_ends(self):
        r, ps, t = final([300, 200, 100, 0])
        start = [(p.x, p.z) for p in ps]
        for p in ps:
            steer(p, 0, -1, t=t + 1)
        r.tick(t + 1, .05)
        self.assertEqual([(p.x, p.z) for p in ps[:3]], start[:3])
        self.assertNotEqual((ps[3].x, ps[3].z), start[3])
        end = t + s.CEREMONY_SECONDS
        self.assertTrue(r.on_podium(ps[0], end - .001))
        self.assertFalse(r.on_podium(ps[0], end))
        steer(ps[0], 0, -1, t=end)
        r.tick(end, .05)
        self.assertNotEqual((ps[0].x, ps[0].z), start[0])

    def test_ceremony_data_in_the_snapshot_and_reset(self):
        r, ps, t = contest(['tree'])
        self.assertIsNone(r.ceremony_data(t))
        self.assertIsNone(r.snapshot(t)['ceremony'])
        for p, v in zip(ps, (300, 200, 100)):
            p.total = v
        r.stop(t)
        d = r.snapshot(t + 3.14159)['ceremony']
        self.assertEqual(set(d), {'age', 'honours', 'podium', 'awards', 'played', 'ratings'})
        self.assertEqual((d['age'], d['played'], d['ratings']), (3.14, ['tree'], {}))
        self.assertEqual(r.ceremony_data(t - 1)['age'], 0.)
        json.dumps(d)
        ps[0].stats = {'hits': 1}; ps[0].ball = .5
        r.reset()
        self.assertEqual((r.ceremony_at, r.podium, r.honours, r.final_awards, r.ratings, r.snowmen), (None, [], [], [], {}, []))
        self.assertEqual((ps[0].stats, ps[0].ball, ps[0].lap_at), ({}, 0., None))


class Awards(unittest.TestCase):
    def test_best_values_ties_units_and_german_decimals(self):
        r, ps = room(5)
        ps[0].stats = {'toss': 42.5, 'hits': 1, 'lap': 41.25, 'ornaments': 2, 'emotes': 0}
        ps[1].stats = {'toss': 42.5, 'hits': 3, 'lap': 40.0, 'ornaments': 1}
        ps[2].stats = {'snowmen': 1, 'tallest': 3.1}
        ps[3].bells = 0b1011
        rows = r.compute_awards()
        by = {row[1]: row for row in rows}
        self.assertEqual(by['Weitester Wurf'], ['📏', 'Weitester Wurf', ['P0', 'P1'], '42,5 m'])
        self.assertEqual(by['Schnellste Schlittenrunde'], ['🛷', 'Schnellste Schlittenrunde', ['P1'], '40,0 s'])
        self.assertEqual(by['Schneeball-Ass'][2:], [['P1'], '3 Treffer'])
        self.assertEqual(by['Baumschmuck-Profi'][2:], [['P0'], '2 Kugeln'])
        self.assertEqual(by['Schneemann-Bauprofi'][2:], [['P2'], '1 Schneemann'])
        self.assertEqual(by['Höchster Schneemann'][2:], [['P2'], '3,1 m'])
        self.assertEqual(by['Glöckchen-Finder'][2:], [['P3'], '3 Glöckchen'])
        self.assertNotIn('Stimmungskanone', by)
        order = [a[2] for a in s.AWARDS]
        self.assertEqual([row[1] for row in rows], [title for title in order if title in by])
        json.dumps(rows)

    def test_at_most_four_names(self):
        r, ps = room(6)
        for p in ps:
            p.stats = {'hits': 2}
        self.assertEqual(r.compute_awards(), [['❄️', 'Schneeball-Ass', ['P0', 'P1', 'P2', 'P3'], '2 Treffer']])

    def test_final_keeps_the_awards(self):
        r, ps, t = contest(['tree'])
        ps[1].stats = {'horns': 3}
        r.stop(t)
        self.assertEqual(r.final_awards, [['📯', 'Lautester Wichtel', ['P1'], '3× getrötet']])
        self.assertEqual(r.ceremony_data(t)['awards'], r.final_awards)

    def test_statistics_are_counted(self):
        p = s.Player('A', None, WS())
        p.count('hits'); p.count('hits', 2)
        p.record('toss', 30); p.record('toss', 20); p.record('toss', 35)
        p.record('lap', 50.5, low=True); p.record('lap', 60, low=True); p.record('lap', 45.25, low=True)
        self.assertEqual(p.stats, {'hits': 3, 'toss': 35, 'lap': 45.25})
        self.assertTrue(p.set_emote('wave', 100.))
        self.assertEqual(p.stats['emotes'], 1)

    def test_a_pause_does_not_count_into_the_lap_time(self):
        r, ps, t = contest(['sleigh'])
        p = ps[0]; p.lap_at = t + 1
        self.assertTrue(r.pause(t + 2))
        self.assertTrue(r.resume(t + 5))
        self.assertAlmostEqual(p.lap_at, t + 4, places=5)


class Ratings(unittest.TestCase):
    def test_votes_are_validated_and_the_last_vote_counts(self):
        r, ps, t = final([300, 200, 100])
        p = ps[0]
        self.assertEqual(r.played(), ['tree'])
        for stars in (0, 6, '5', 5.0, True, None):
            self.assertFalse(r.rate(p, 'tree', stars, t), stars)
        self.assertFalse(r.rate(p, 'sleigh', 5, t), 'not played')
        self.assertFalse(r.rate(p, 3, 5, t))
        self.assertTrue(r.rate(p, 'tree', 4, t))
        self.assertFalse(r.rate(p, 'tree', 5, t + s.RATE_COOLDOWN - .001), 'cooldown')
        self.assertTrue(r.rate(p, 'tree', 5, t + s.RATE_COOLDOWN))
        self.assertTrue(r.rate(ps[1], 'tree', 2, t))
        self.assertEqual(r.rating_counts(), {'tree': [0, 1, 0, 0, 1]})
        self.assertEqual(r.rating_report(), {'tree': {'average': 3.5, 'votes': 2, 'stars': [0, 1, 0, 0, 1]}})
        self.assertEqual(r.ceremony_data(t)['ratings'], {'tree': [0, 1, 0, 0, 1]})

    def test_only_in_the_final(self):
        r, ps, t = contest(['tree'])
        r.history = [{'round': 1, 'game': 'tree', 'results': []}]
        self.assertFalse(r.rate(ps[0], 'tree', 5, t))

    def test_played_games_in_order_without_repeats(self):
        r, ps = room()
        r.history = [{'game': g} for g in ('tree', 'sleigh', 'tree', 'snowman')]
        self.assertEqual(r.played(), ['tree', 'sleigh', 'snowman'])

    def test_a_new_ceremony_starts_without_votes(self):
        r, ps, t = final([300, 200, 100])
        r.rate(ps[0], 'tree', 5, t)
        r.begin_ceremony(t + 1)
        self.assertEqual(r.rating_counts(), {})


class SnowRules(unittest.TestCase):
    def test_deep_snow_only_off_the_plaza_paths_ice_and_houses(self):
        # rc.18: the Wichtelstube (-15, -37) and the Café (15, -37) are walkable rooms, so indoors.
        for x, z in [(0, 5), (12, 0), (0, -25), (0, 26), (36, 34), (-34, -25), (34, -25), (-3.25, 40), (-15, -37), (15, -37)]:
            self.assertFalse(s.snowy(x, z), (x, z))
        for x, z in [(-30, 40), (-40, 30), (30, -45), (50, 45), (-30, 37.25)]:
            self.assertTrue(s.snowy(x, z), (x, z))
        # Shared reference with tests/festive.test.js (public/festive.js snowy()). rc.18: 2015 -> 1997,
        # the 18 grid points inside the two walkable rooms are indoors now.
        self.assertEqual(sum(s.snowy(x, z) for x in range(-66, 67, 3) for z in range(-51, 117, 3)), 1997)
        self.assertEqual(s.PATHS, s.WORLD['paths'])

    def test_heavy_balls_slow_the_elf_down(self):
        self.assertEqual([round(s.ball_speed(r), 6) for r in (.3, .7, 1.1, 1.5)], [1, .825, .65, .65])

    def test_snowman_height(self):
        self.assertEqual(s.snowman_height([[1.0, 'a'], [.8, 'a'], [.6, 'b']]), 4.1)

    def test_shared_numbers_with_the_browser(self):
        js = (ROOT / 'public/festive.js').read_text(encoding='utf-8')
        self.assertEqual(int(re.search(r'export const CEREMONY_SECONDS=(\d+);', js).group(1)), s.CEREMONY_SECONDS)
        beats = re.search(r'export const BEATS=Object\.freeze\((\[.*?\])\);', js).group(1)
        beats = json.loads(beats.replace("'", '"').replace('CEREMONY_SECONDS', str(int(s.CEREMONY_SECONDS))))
        self.assertEqual([tuple(b) for b in beats], list(s.CEREMONY_BEATS))
        layout = json.loads((ROOT / 'public/world-layout.json').read_text(encoding='utf-8'))
        self.assertEqual((layout['snowman'], layout['podium'], layout['paths']), (s.SNOW, s.PODIUM, s.PATHS))


class Snowman(unittest.TestCase):
    def setUp(self):
        self.r, self.ps, self.t = contest(['snowman'])
        self.p, self.q = self.ps[0], self.ps[1]

    def holding(self, p, r, x, z, a=0.):
        p.item, p.ball, p.x, p.z, p.a, p.y = 'ball', r, x, z, a, 0.

    def stack(self, x, z, balls, deco=()):
        self.r.snow_seq += 1
        st = {'id': self.r.snow_seq, 'x': x, 'z': z, 'a': 0., 'balls': [list(b) for b in balls], 'deco': list(deco)}
        self.r.snowmen.append(st)
        return st

    def test_starting_a_ball_in_deep_snow_at_the_pile_and_deko_at_herr_frost(self):
        r, p, t = self.r, self.p, self.t
        p.x, p.z = -30, 40
        self.assertTrue(r.snowman_interact(p, t)); self.assertEqual((p.item, p.ball), ('ball', s.SNOW['start']))
        self.q.x, self.q.z = 0., 30.
        self.assertFalse(r.snowman_interact(self.q, t), 'no snow on the path')
        self.assertEqual(self.q.item, '')
        p.item = ''; p.x, p.z = s.STATIONS['snowpile'][:2]
        self.assertTrue(r.snowman_interact(p, t)); self.assertEqual((p.item, p.ball), ('ball', s.SNOW['pile']))
        p.item = ''; p.x, p.z = s.STATIONS['snowman'][:2]
        self.assertTrue(r.snowman_interact(p, t)); self.assertEqual(p.item, 'deko')
        p.item = 'cookie'; p.x, p.z = -30, 40
        self.assertFalse(r.snowman_interact(p, t)); self.assertEqual(p.item, 'cookie')
        p.item = ''; p.y = .5
        self.assertFalse(r.snowman_interact(p, t), 'no snowball in mid-air')

    def test_the_ball_grows_with_the_distance_rolled_in_deep_snow(self):
        r, p, t = self.r, self.p, self.t
        self.holding(p, .3, -30., 36.)
        for i in range(10):
            tt = t + .05 * (i + 1); steer(p, 0, 1, t=tt); r.tick(tt, .05)
        moved = p.z - 36
        self.assertGreater(moved, 2.5)
        self.assertAlmostEqual(p.ball ** 2, .3 ** 2 + s.SNOW['grow'] * moved, places=9)
        self.assertEqual(r.snapshot(tt)['progress'][p.id], [round(p.ball, 3), 0])

    def test_no_growth_on_the_paths_and_a_size_limit(self):
        r, p, t = self.r, self.p, self.t
        self.holding(p, .5, 0., 30.)
        for i in range(10):
            tt = t + .05 * (i + 1); steer(p, 0, 1, t=tt); r.tick(tt, .05)
        self.assertGreater(p.z, 31.)
        self.assertEqual(p.ball, .5)
        self.holding(p, s.SNOW['max'] - .001, -30., 36.)
        for i in range(10):
            tt = t + 1 + .05 * (i + 1); steer(p, 0, 1, t=tt); r.tick(tt, .05)
        self.assertEqual(p.ball, s.SNOW['max'])

    def test_a_big_ball_is_slower(self):
        r, t = self.r, self.t
        self.holding(self.p, .3, -30., 36.); self.holding(self.q, s.SNOW['max'], -40., 26.)
        steer(self.p, 0, 1, t=t + .05); steer(self.q, 0, 1, t=t + .05)
        r.tick(t + .05, .05)
        self.assertAlmostEqual((self.q.z - 26) / (self.p.z - 36), 1 - s.SNOW['slow'], places=6)

    def test_setting_down_a_base(self):
        r, p, t = self.r, self.p, self.t
        self.holding(p, s.SNOW['base'] - .01, -30., 36.)
        self.assertFalse(r.snowman_interact(p, t)); self.assertEqual(p.item, 'ball')
        p.ball = .8
        self.assertTrue(r.snowman_interact(p, t))
        self.assertEqual((p.item, p.ball), ('', 0.))
        st = r.snowmen[0]
        self.assertEqual((st['x'], st['z'], st['a'], st['balls'], st['deco']), (-30., 37.25, round(math.pi, 2), [[.8, p.id]], []))
        self.assertTrue(any(e[1] == 'snowstack' for e in r.sfx))
        self.assertEqual(p.raw, 0, 'no points before the snowman is finished')
        # Too close to the first stack (gap), then far enough.
        self.holding(self.q, .8, -28., 36.)
        self.assertFalse(r.snowman_interact(self.q, t))
        self.holding(self.q, .8, -27.5, 36.)
        self.assertTrue(r.snowman_interact(self.q, t))

    def test_no_base_on_paths_in_walls_or_outside(self):
        r, p, t = self.r, self.p, self.t
        for x, z, a in [(-4.5, 40., math.pi / 2), (-45.5, 38., -math.pi / 2), (s.BOUNDS[0] + 1, 20., -math.pi / 2)]:
            self.holding(p, .8, x, z, a)
            self.assertFalse(r.snowman_interact(p, t), (x, z))
        self.holding(p, .8, -30., 36.)
        r.snowmen = [{'id': i, 'x': 60., 'z': 100. + i, 'a': 0., 'balls': [[.8, 'x']], 'deco': []} for i in range(s.SNOW['limit'])]
        self.assertFalse(r.snowman_interact(p, t), 'limit')

    def test_stacking_needs_smaller_balls(self):
        r, p, t = self.r, self.p, self.t
        st = self.stack(-30., 40., [[.8, p.id]])
        for size in (.75, s.SNOW['min'] - .01):
            self.holding(p, size, -30., 38.)
            self.assertFalse(r.snowman_interact(p, t), size)
            self.assertEqual(len(st['balls']), 1)
        self.holding(p, .7, -30., 38.)
        self.assertTrue(r.snowman_interact(p, t))
        self.holding(p, .6, -30., 38.)
        self.assertTrue(r.snowman_interact(p, t))
        self.assertEqual([b[0] for b in st['balls']], [.8, .7, .6])
        self.holding(p, .45, -30., 38.)
        self.assertFalse(r.snowman_interact(p, t), 'finished, and too small for a new base')

    def test_out_of_reach_or_behind_a_wall(self):
        r, p, t = self.r, self.p, self.t
        st = self.stack(-30., 40., [[.8, p.id]])
        self.holding(p, .6, -30., 40. - .8 - s.SNOW['reach'] - .05)
        self.assertFalse(r.snowman_interact(p, t))
        self.assertEqual(len(st['balls']), 1)

    def test_finished_snowman_points_shared_by_the_builders(self):
        r, p, q, t = self.r, self.p, self.q, self.t
        st = self.stack(-30., 40., [[.8, p.id], [.6, q.id]])
        self.holding(q, .45, -30., 38.)
        self.assertTrue(r.snowman_interact(q, t))
        self.assertEqual(p.raw, round(40 * .8 ** 3) + 15)
        self.assertEqual(q.raw, round(40 * .6 ** 3) + round(40 * .45 ** 3) + 15)
        h = s.snowman_height(st['balls'])
        self.assertEqual((p.stats, q.stats), ({'snowmen': 1, 'tallest': h}, {'snowmen': 1, 'tallest': h}))
        self.assertTrue(any(e[1] == 'finish' for e in r.sfx))
        self.assertFalse(any('Riesenschneemann' in e for e in r.events))
        self.assertEqual(r.snapshot(t)['progress'][q.id], [0, 1])

    def test_giant_bonus_event_and_the_final_stretch(self):
        r, p, t = self.r, self.p, self.t
        r.stretch = True
        self.stack(-30., 40., [[1.0, p.id], [.8, p.id]])
        self.holding(p, .6, -30., 37.5)
        self.assertTrue(r.snowman_interact(p, t))
        self.assertEqual(p.raw, 2 * (40 + 20 + 9 + 15 + 10))
        self.assertEqual(r.events[-1], '⛄ Riesenschneemann (4,1 m) von P0!')

    def test_decorating_a_finished_snowman(self):
        r, p, t = self.r, self.p, self.t
        unfinished = self.stack(-40., 30., [[.8, p.id]])
        p.item, p.x, p.z = 'deko', -40., 28.5
        self.assertFalse(r.snowman_interact(p, t)); self.assertEqual(p.item, 'deko')
        st = self.stack(-30., 40., [[.8, p.id], [.6, p.id], [.45, p.id]])
        for i in range(3):
            p.item, p.x, p.z = 'deko', -30., 38.
            self.assertTrue(r.snowman_interact(p, t))
            self.assertEqual(p.raw, s.SNOW['deco'] * (i + 1))
        p.item = 'deko'
        self.assertFalse(r.snowman_interact(p, t), 'nose, hat and scarf only')
        self.assertEqual((len(st['deco']), unfinished['deco']), (3, []))
        self.assertEqual(r.snapshot(t)['snowmen'], [[unfinished['id'], -40., 30., 0., [.8], 0], [st['id'], -30., 40., 0., [.8, .6, .45], 3]])

    def test_dropping_the_ball_and_the_next_round_clear_it(self):
        r, p, t = self.r, self.p, self.t
        self.holding(p, .6, -30., 36.)
        p.last_action = -1e12
        r.action(p, 'drop')
        self.assertEqual((p.item, p.ball), ('', 0.))
        self.stack(-30., 40., [[.8, p.id]])
        self.holding(p, .6, -30., 36.)
        nxt = r.started + s.ROUND_US / s.CLOCK_SCALE + s.FREE_US / s.CLOCK_SCALE + .01
        r.update_phase(nxt)
        self.assertEqual(r.round, 1)
        self.assertEqual((r.snowmen, p.item, p.ball), ([], '', 0.))
        self.assertEqual(r.snapshot(nxt)['snowmen'], [])


if __name__ == '__main__':
    unittest.main()
