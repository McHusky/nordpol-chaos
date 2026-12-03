"""rc.9 regression tests: teams and the roaming Krampus."""
import math, pathlib, random, unittest
import server as s


class WS:
    closed = False


def room_with(n, mode='auto'):
    players = [s.Player(f'P{i}', None, WS()) for i in range(n)]
    r = s.Room('ABCDE', players[0], 30)
    for p in players[1:]:
        r.players[p.id] = p
    r.team_mode = mode
    return r, players


class Teams(unittest.TestCase):
    def test_team_count_rules(self):
        self.assertEqual([s.team_count('auto', n) for n in (1, 3, 4, 11, 12, 100)], [0, 0, 2, 2, 4, 4])
        self.assertEqual(s.team_count('off', 50), 0)
        self.assertEqual(s.team_count('2', 2), 2)
        self.assertEqual(s.team_count('2', 1), 0)
        self.assertEqual(s.team_count('4', 3), 3)
        self.assertEqual(s.TEAM_MODES[0], 'auto')

    def test_start_balances_online_players_only(self):
        r, ps = room_with(14)
        ps[-1].ws = None  # offline players get no team
        r.start(30)
        sizes = {k: sum(p.team == k for p in ps) for k in r.teams}
        self.assertEqual(len(r.teams), 4)
        self.assertLessEqual(max(sizes.values()) - min(sizes.values()), 1)
        self.assertEqual(sum(sizes.values()), 13)
        self.assertEqual(ps[-1].team, '')
        self.assertIn('4 Teams', ' '.join(r.events))
        self.assertEqual(ps[0].data()[27], ps[0].team)
        snap = r.snapshot(s.now())
        self.assertEqual(sorted(row[0] for row in snap['teams']), sorted(r.teams))
        self.assertEqual(sum(row[2] for row in snap['teams']), 13)

    def test_few_players_keep_the_individual_game(self):
        r, ps = room_with(3)
        r.start(30)
        self.assertEqual(r.teams, [])
        self.assertTrue(all(p.team == '' for p in ps))
        self.assertEqual(r.snapshot(s.now())['teams'], [])
        r.round = 0; ps[0].raw = 5; r.award()
        self.assertNotIn('Rundensieg', r.events[-1])

    def test_team_round_score_is_the_member_average(self):
        r, ps = room_with(4, '2')
        r.start(30)
        a, b = r.teams
        for p, team in zip(ps, (a, b, b, b)):
            p.team = team
        r.round = 0
        ps[0].raw, ps[1].raw, ps[2].raw, ps[3].raw = 40, 30, 0, 0
        r.award()
        # Ranks: P0 1000, P1 750, P2/P3 0 points. Team a: 1000/1, team b: 750/3.
        self.assertEqual(r.team_points, {a: 1000, b: 250})
        self.assertEqual(r.team_round[0], [a, 1000, 1])
        self.assertEqual(r.history[-1]['teams'], r.team_round)
        self.assertIn('Rundensieg: ' + s.TEAM_NAMES[a], r.events[-1])
        r.award()
        self.assertEqual(r.team_points[a], 1000, 'awarding twice does not count twice')

    def test_late_joiner_goes_to_the_smallest_then_trailing_team(self):
        r, ps = room_with(5, '2')
        r.start(30)
        small = min(r.teams, key=lambda k: sum(p.team == k for p in ps))
        late = s.Player('Late', None, WS()); r.players[late.id] = late; r.join_team(late)
        self.assertEqual(late.team, small)
        r.team_points = {r.teams[0]: 500, r.teams[1]: 100}
        later = s.Player('Later', None, WS()); r.players[later.id] = later; r.join_team(later)
        self.assertEqual(later.team, r.teams[1])
        before = later.team; r.join_team(later)
        self.assertEqual(later.team, before, 'a reconnect keeps the team')

    def test_snowballs_only_score_against_other_teams(self):
        r, ps = room_with(4, '2')
        r.start(30)
        shooter, mate, rival = ps[0], ps[1], ps[2]
        mate.team = shooter.team; rival.team = next(k for k in r.teams if k != shooter.team)
        r._started_us = None  # keep the phase fixed while ticking
        r.phase = 'contest'; r.game = 'snowballs'; t = s.now()
        for target in (mate, rival):
            for q in ps:
                q.x, q.z = 50., 50.
            shooter.x, shooter.z = -20., -8.
            target.x, target.z = -20., -6.
            r.projectiles = [[1, shooter.id, -20., -7., 1.1, 0., 21., 2.1, 'snowball', 0]]
            r.tick(t, .05)
        self.assertEqual(shooter.raw, 10)

    def test_final_team_ranking_and_announcement(self):
        r, ps = room_with(4, '2')
        r.start(30)
        a, b = r.teams
        r.team_points = {a: 300, b: 900}
        r.phase = 'free'
        r.stop(s.now())
        self.assertEqual([row['team'] for row in r.final_teams], [b, a])
        self.assertEqual(r.final_teams[0]['name'], s.TEAM_NAMES[b])
        self.assertIn('Teamsieg: ' + s.TEAM_NAMES[b], r.events[-1])
        self.assertIn('team', r.final_results[0])
        self.assertEqual(r.snapshot(s.now())['finalTeams'], r.final_teams)
        r.reset()
        self.assertEqual((r.teams, r.final_teams), ([], []))
        self.assertTrue(all(p.team == '' for p in r.players.values()))


def krampus_room(n=1):
    r, ps = room_with(n)
    t = 1000.
    r.next_krampus = t - 1
    r.krampus_tick(t, .05)
    return r, ps, t


class RoamingKrampus(unittest.TestCase):
    def test_dens_are_walkable_and_connected_to_the_village(self):
        for x, z in s.KRAMPUS_DENS:
            self.assertFalse(s.blocked(x, z, s.NAV_MARGIN))
            self.assertTrue(s.BOUNDS[0] <= x <= s.BOUNDS[1] and s.BOUNDS[2] <= z <= s.BOUNDS[3])
            path = s.nav_path(x, z, 0, 8)
            self.assertTrue(path, f'den {(x, z)} reaches the plaza')
            self.assertTrue(all(not s.blocked(px, pz, s.NAV_MARGIN) for px, pz in path))

    def test_appears_only_in_lobby_and_preparation(self):
        r, ps, t = krampus_room()
        self.assertIsNotNone(r.krampus)
        self.assertIn('Krampus ist im Dorf', r.events[-1])
        self.assertTrue(any(e[1] == 'krampusRoar' for e in r.sfx))
        data = r.snapshot(t)['krampus']
        self.assertEqual(len(data), 8)
        r.phase = 'contest'
        r.krampus_tick(t + 1, .05)
        self.assertIsNone(r.krampus, 'a starting discipline sends him away')
        r.next_krampus = t
        r.krampus_tick(t + 2, .05)
        self.assertIsNone(r.krampus, 'never during a discipline')

    def test_walking_elves_get_caught_sprinting_elves_escape(self):
        for run in (False, True):
            r, (p,), t = krampus_room()
            p.x, p.z = -30., -6.
            k = r.krampus
            k['x'], k['z'], k['born'], k['until'] = -38., -6., t - 2, t + 500
            caught = None
            for i in range(int(12 / .05)):
                t += .05
                p.mx, p.mz, p.run, p.last_input = 1., 0., run, t
                r.tick(t, .05)
                if p.knock_until > t:
                    caught = i
                    break
            if run:
                self.assertIsNone(caught, 'sprinting escapes')
                self.assertGreater(math.hypot(p.x - k['x'], p.z - k['z']), 15)
            else:
                self.assertIsNotNone(caught, 'walking gets caught')

    def test_catch_knocks_down_drops_gift_and_protects(self):
        r, (p,), t = krampus_room()
        k = r.krampus
        k['born'] = t - 2
        p.x, p.z, p.item = 0., 8., 'gift'
        k['x'], k['z'] = 0., 7.2
        props = len(r.props)
        r.krampus_tick(t, .05)
        self.assertGreater(p.knock_until, t)
        self.assertEqual(p.item, '')
        self.assertEqual(len(r.props), props + 1)
        self.assertIn('erwischt', r.events[-1])
        self.assertFalse(r.krampus_prey(p, t + 1), 'not caught again right away')
        self.assertTrue(any(e[1] == 'krampusCatch' and e[5] == p.id for e in r.sfx))

    def test_benches_houses_and_switched_off_players_are_safe(self):
        r, ps, t = krampus_room(4)
        k = r.krampus
        k['born'] = t - 2
        seated, inside, off, free = ps
        seated.seat = '0:0'; inside.x, inside.z = -40., -30.; off.scare_off = True
        self.assertTrue(s.indoors(inside.x, inside.z))
        for p in (seated, inside, off):
            self.assertFalse(r.krampus_prey(p, t))
        self.assertTrue(r.krampus_prey(free, t))
        r.next_scare = t - 1
        for q in (seated, inside, free):
            q.last_scare = t
        r.scare_tick(t)
        self.assertFalse(off.scare_pending, 'switched off also means no jump scare')

    def test_snowballs_drive_him_away_and_he_drops_his_sack(self):
        r, ps, t = krampus_room(3)
        k = r.krampus
        k['born'] = t - 2
        k['x'], k['z'] = 0., 20.
        for q in ps:
            q.x, q.z = 40., -40.
        self.assertEqual(k['need'], s.krampus_hits_needed(3))
        thrower = ps[1]
        props = len(r.props)
        for i in range(k['need']):
            r.projectiles = [[i + 1, thrower.id, k['x'], k['z'] - 1.4, 1.4, 0., 21., 2.1, 'snowball', 0]]
            r.tick(t, .05)
            t += .05
        self.assertTrue(k['flee'])
        self.assertEqual(k['hits'], k['need'])
        self.assertIn('Krampus vertrieben', ' '.join(r.events))
        self.assertIn(thrower.name, ' '.join(r.events))
        self.assertGreater(len(r.props), props)
        self.assertEqual(r.snapshot(t)['krampus'][3], 1)
        for _ in range(int(40 / .05)):
            t += .05
            r.krampus_tick(t, .05)
            if r.krampus is None:
                break
        self.assertIsNone(r.krampus, 'he leaves the village after being driven off')

    def test_more_players_need_more_hits(self):
        self.assertLess(s.krampus_hits_needed(1), s.krampus_hits_needed(100))
        self.assertLessEqual(s.krampus_hits_needed(100), 20)

    def test_nobody_to_chase_means_no_krampus(self):
        r, (p,) = room_with(1)
        t = 1000.
        p.scare_off = True
        r.next_krampus = t - 1
        r.krampus_tick(t, .05)
        self.assertIsNone(r.krampus)



class FinalStretchAndScaling(unittest.TestCase):
    def test_last_seconds_of_a_discipline_count_double(self):
        r, (p, q) = room_with(2)
        r.start(30)
        t0 = r.started
        r.update_phase(t0 + (s.FREE_US + 1) / s.CLOCK_SCALE)
        self.assertEqual((r.phase, r.stretch), ('contest', False))
        r.gain(p, 10)
        self.assertEqual(p.raw, 10)
        r.update_phase(t0 + (s.CONTEST_END_US - s.STRETCH_US + 1) / s.CLOCK_SCALE)
        self.assertTrue(r.stretch)
        self.assertIn('Schlussspurt', r.events[-1])
        self.assertTrue(r.snapshot(t0)['stretch'])
        r.gain(p, 10)
        self.assertEqual(p.raw, 30)
        events = len(r.events)
        r.update_phase(t0 + (s.CONTEST_END_US - s.STRETCH_US + 2) / s.CLOCK_SCALE)
        self.assertEqual(len(r.events), events, 'announced once')
        r.update_phase(t0 + (s.CONTEST_END_US + 1) / s.CLOCK_SCALE)
        self.assertEqual((r.phase, r.stretch), ('results', False))
        self.assertEqual(s.STRETCH_US, s.ROUND_US // 10)

    def test_every_point_gain_uses_the_stretch_helper(self):
        src = (pathlib.Path(__file__).resolve().parent.parent / 'server.py').read_text(encoding='utf-8')
        self.assertNotIn('raw+=', src.replace('p.raw+=points*', ''))

    def test_star_fields_grow_with_the_group(self):
        for n, ice, hunt in ((2, 24, 32), (60, 30, 40), (100, 48, 64)):
            r, ps = room_with(n)
            r.start(30); r.game = 'ice'; r.schedule = ['ice'] * 6
            r.update_phase(r.started + (s.FREE_US + 1) / s.CLOCK_SCALE)
            self.assertEqual(len(r.stars), ice)
            r2, _ = room_with(n)
            r2.start(30); r2.schedule = ['hunt'] * 6
            r2.update_phase(r2.started + (s.FREE_US + 1) / s.CLOCK_SCALE)
            self.assertEqual(len(r2.stars), hunt)


class EmoteClockBoundaries(unittest.TestCase):
    """The main CI run after the rc.9 merge failed in test_cosmetics: (t+3)-t rounded
    below 3.0 for the runner's clock value, so an emote was still active at exactly
    t+3. Emote duration and cooldown must hold for every clock value."""

    @staticmethod
    def rounding_traps(duration):
        # Clock values (monotonic seconds) where (t+d)-t < d in floating point.
        return [t for t in (50.0 + i * 0.731 for i in range(100000)) if (t + duration) - t < duration]

    def test_trap_values_exist(self):
        # Keeps the test honest: without such values the checks below prove nothing.
        self.assertIn(62.427, self.rounding_traps(s.EMOTE_SECONDS))
        self.assertTrue(self.rounding_traps(s.EMOTE_COOLDOWN))

    def test_emote_ends_exactly_after_its_duration(self):
        for t in self.rounding_traps(s.EMOTE_SECONDS) + [62.427, 1000.0, 123456.789]:
            p = s.Player('A', None, WS())
            self.assertTrue(p.set_emote('wave', t))
            self.assertEqual(p.data(t + 1)[13], 'wave', t)
            self.assertEqual(p.data(t + s.EMOTE_SECONDS)[13:15], ['', 0], t)

    def test_emote_cooldown_ends_exactly(self):
        for t in self.rounding_traps(s.EMOTE_COOLDOWN):
            p = s.Player('A', None, WS())
            self.assertTrue(p.set_emote('wave', t))
            self.assertFalse(p.set_emote('dance', t + s.EMOTE_COOLDOWN - .01), t)
            self.assertTrue(p.set_emote('dance', t + s.EMOTE_COOLDOWN), t)


class CooldownDeadlines(unittest.TestCase):
    """The fix PR for the emote then failed in CI on the party horn (3 s cooldown, probed
    at exactly t+3). All server cooldowns and lifetimes compare deadlines now."""

    def test_horn_cooldown_ends_exactly(self):
        traps = EmoteClockBoundaries.rounding_traps(3)
        self.assertTrue(traps)
        for t in traps:
            p = s.Player('A', None, WS()); r = s.Room('ABCDE', p, 30)
            r.horn(p, t); r.horn(p, t + 1); self.assertEqual(len(r.sfx), 1, t)
            r.horn(p, t + 3); self.assertEqual(len(r.sfx), 2, t)

    def test_no_elapsed_time_comparisons_in_server(self):
        # "t-start<d" rounds differently from "start+d" at the boundary; use "t<start+d".
        import re
        code = [l for l in (pathlib.Path(s.__file__).read_text(encoding='utf-8')).splitlines() if not l.lstrip().startswith('#')]
        elapsed = re.compile(r"(?<![A-Za-z_0-9.\]])(?:t|now\(\))\s*-\s*[A-Za-z_][A-Za-z_0-9.]*(?:\[[^\]]*\])?\s*(?:<=|>=|<|>)")
        self.assertEqual([l.strip()[:80] for l in code if elapsed.search(l)], [])


if __name__ == '__main__':
    unittest.main()
