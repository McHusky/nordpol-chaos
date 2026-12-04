"""rc.14 regression tests: the tree ("Lichterbaum": rarer ornaments farther out, shared light
stages with a bonus for every helper, the top star) and the snowball fight ("Schneeballkönig":
pop-up targets, the crown on the best elf, the bonus for a hit on the king).

Every time is an explicit deadline relative to the round start, never now(): the clock
boundary harness pins server.now() to adversarial constants (tests/clock_boundaries.py)."""
import json, math, random, unittest
from pathlib import Path
import server as s

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = json.loads((ROOT / 'public/world-layout.json').read_text(encoding='utf-8'))
TF, SF = s.TREEFEST, s.SNOWFIGHT


class WS:
    closed = False


def room(n=2, game='tree'):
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


def at_tree(p):
    x, z, rad = s.STATIONS['tree']; p.x, p.z = x, z - (rad - .3)


def ornament(p, color='red'):
    p.item = 'ornament-' + color


class Numbers(unittest.TestCase):
    def test_numbers_come_from_the_world_layout(self):
        self.assertEqual(TF, LAYOUT['treefest'])
        self.assertEqual(SF, LAYOUT['snowfight'])

    def test_rarer_colours_lie_farther_out(self):
        ring = TF['ring']
        self.assertLess(ring['red'], ring['blue'])
        self.assertLess(ring['blue'], ring['gold'])
        self.assertLess(ring['gold'], TF['outer'])
        self.assertEqual(set(ring), set(s.ORNAMENT_VALUES))
        lo, hi = TF['starRing']
        self.assertLessEqual(ring['gold'], lo)
        self.assertLess(lo, hi)

    def test_stage_and_star_points(self):
        self.assertEqual(TF['stages'], 3)
        self.assertGreater(TF['star'], max(s.ORNAMENT_VALUES.values()))
        self.assertGreater(TF['stageBonus'], 0)

    def test_target_numbers_are_sane(self):
        self.assertLess(SF['points']['elf'], SF['points']['gold'])
        self.assertLess(SF['ring'][0], SF['ring'][1])
        self.assertGreater(SF['life'], SF['respawn'])
        self.assertLessEqual(SF['targets'], SF['maxTargets'])
        self.assertGreater(SF['king'], 0)
        self.assertGreater(SF['kingBonus'], 0)


class Ornaments(unittest.TestCase):
    def test_every_ornament_lies_beyond_its_colour_ring(self):
        random.seed(14)
        r, _ = room(40)
        self.assertEqual(len(r.ornaments), 80)
        for _ in range(3):
            for q in r.ornaments:
                d = math.hypot(q[1], q[2])
                with self.subTest(ornament=q):
                    self.assertGreaterEqual(d, TF['ring'][q[3]] - .01)
                    self.assertFalse(s.indoors(q[1], q[2]))
            r.seed_ornaments()

    def test_a_picked_ornament_respawns_beyond_its_ring(self):
        random.seed(3)
        r, (p, _) = room()
        for i in range(60):
            q = r.ornaments[i % len(r.ornaments)]
            p.x, p.z, p.item, p.last_action = q[1], q[2], '', 0.
            r.action(p, 'interact')
            self.assertEqual(p.item, 'ornament-' + q[3])
            new = r.ornaments[i % len(r.ornaments)]
            self.assertGreaterEqual(math.hypot(new[1], new[2]), TF['ring'][new[3]] - .01)


class LightStages(unittest.TestCase):
    def setUp(self):
        self.r, self.ps = room(3)
        self.t = contest_start(self.r) + 5

    def deliver(self, p, color='red'):
        ornament(p, color); self.r.deliver_ornament(p, self.t)

    def test_need_grows_with_online_players(self):
        self.assertEqual(self.r.tree_need(), TF['stage'] + TF['perPlayer'] * 3)
        self.ps[2].ws = None
        self.assertEqual(self.r.tree_need(), TF['stage'] + TF['perPlayer'] * 2)

    def test_stage_lights_exactly_at_the_threshold_and_pays_every_helper(self):
        r, (a, b, c) = self.r, self.ps
        need = r.tree_need()
        self.deliver(a, 'red')
        for _ in range(need - 2):
            self.deliver(b, 'blue')
        self.assertEqual((r.tree_stage, r.tree_count), (0, need - 1))
        raw = (a.raw, b.raw, c.raw)
        self.deliver(b, 'blue')
        self.assertEqual(r.tree_stage, 1)
        self.assertEqual(a.raw, raw[0] + TF['stageBonus'])
        self.assertEqual(b.raw, raw[1] + s.ORNAMENT_VALUES['blue'] + TF['stageBonus'])
        self.assertEqual(c.raw, 0, 'only helpers of this round get the bonus')
        self.assertEqual(r.events[-1], f'✨ Lichterstufe 1 von 3! 2 Helfer bekommen je +{TF["stageBonus"]}.')
        self.assertEqual(r.sfx[-1][1], 'treestage')
        self.assertTrue(any(e[0] == -r.sfx[-1][0] for e in r.effects), 'confetti burst at the tree')

    def test_the_stretch_doubles_the_bonus_through_gain(self):
        r, (a, b, c) = self.r, self.ps
        r.stretch = True
        r.tree_count = r.tree_need() - 1
        self.deliver(a, 'red')
        self.assertEqual(a.raw, 2 * (s.ORNAMENT_VALUES['red'] + TF['stageBonus']))

    def test_several_stages_at_once_when_fewer_players_are_online(self):
        r, (a, b, c) = self.r, self.ps
        self.deliver(a)
        r.tree_count = 3 * r.tree_need() - 1
        before = a.raw
        self.deliver(a)
        self.assertEqual(r.tree_stage, 3)
        self.assertEqual(a.raw, before + s.ORNAMENT_VALUES['red'] + 3 * TF['stageBonus'])
        self.assertIsNotNone(r.top_star)

    def test_stage_never_exceeds_the_last_one(self):
        r, (a, b, c) = self.r, self.ps
        r.tree_count = 10 * r.tree_need()
        self.deliver(a)
        self.assertEqual(r.tree_stage, TF['stages'])
        before = a.raw
        self.deliver(a)
        self.assertEqual(a.raw, before + s.ORNAMENT_VALUES['red'])

    def test_contest_start_resets_the_stages(self):
        r, (a, b, c) = self.r, self.ps
        r.tree_stage, r.tree_helpers, r.top_star = 2, {a.id}, {'x': 1., 'z': 1., 'carrier': None, 'placed': None}
        r.phase = 'free'; r.update_phase(contest_start(r))
        self.assertEqual((r.tree_stage, r.tree_helpers, r.top_star), (0, set(), None))


class TopStar(unittest.TestCase):
    def setUp(self):
        random.seed(5)
        self.r, self.ps = room(3)
        self.t = contest_start(self.r) + 5
        self.r.tree_count = 3 * self.r.tree_need() - 1
        a = self.ps[0]; ornament(a); at_tree(a); self.r.deliver_ornament(a, self.t)
        self.star = self.r.top_star

    def test_star_appears_far_out_and_reachable(self):
        st = self.star
        d = math.hypot(st['x'], st['z'])
        lo, hi = TF['starRing']
        self.assertTrue(lo - .01 <= d <= hi + .01 or (st['x'], st['z']) == (0., 40.))
        self.assertFalse(s.blocked(st['x'], st['z'], 1.5))
        self.assertFalse(s.indoors(st['x'], st['z']))
        self.assertTrue(s.BOUNDS[0] < st['x'] < s.BOUNDS[1] and s.BOUNDS[2] < st['z'] < s.BOUNDS[3])
        self.assertEqual(self.r.events[-1], '🌟 Der Spitzenstern ist aufgetaucht! Wer bringt ihn zur Baumspitze?')
        self.assertEqual(self.r.sfx[-1][1], 'fanfare')

    def test_star_spawns_in_the_ring_over_many_seeds(self):
        for seed in range(40):
            random.seed(seed); self.r.spawn_top_star(self.t)
            st = self.r.top_star
            with self.subTest(seed=seed):
                self.assertFalse(s.indoors(st['x'], st['z']))
                self.assertGreaterEqual(math.hypot(st['x'], st['z']), TF['starRing'][0] - .01)

    def test_take_only_within_reach_and_only_once(self):
        r, (a, b, c) = self.r, self.ps
        st = self.star
        b.x, b.z = st['x'] + TF['reach'] + .05, st['z']
        self.assertFalse(r.take_top_star(b))
        b.x = st['x'] + TF['reach'] - .05
        self.assertTrue(r.take_top_star(b))
        self.assertEqual((st['carrier'], b.item), (b.id, 'topstar'))
        c.x, c.z = st['x'], st['z']
        self.assertFalse(r.take_top_star(c), 'a carried star cannot be taken')
        data = r.tree_data()
        self.assertIsNone(data['star'], 'a carried star is not drawn on the ground')
        self.assertEqual(data['carrier'], b.id)

    def test_interact_takes_the_star_with_free_hands(self):
        r, (a, b, c) = self.r, self.ps
        b.x, b.z, b.item, b.last_action = self.star['x'], self.star['z'], '', 0.
        r.ornaments = []
        r.action(b, 'interact')
        self.assertEqual(b.item, 'topstar')

    def test_star_follows_and_drops_where_the_carrier_was(self):
        r, (a, b, c) = self.r, self.ps
        b.x, b.z = self.star['x'], self.star['z']; r.take_top_star(b)
        b.x, b.z = 3.25, -20.5; r.star_tick()
        self.assertEqual((self.star['x'], self.star['z']), (3.25, -20.5))
        b.item = ''; b.x = 9.; r.star_tick()
        self.assertEqual((self.star['carrier'], self.star['x'], self.star['z']), (None, 3.25, -20.5))
        self.assertEqual(r.tree_data()['star'], [3.25, -20.5])

    def test_star_drops_when_the_carrier_leaves(self):
        r, (a, b, c) = self.r, self.ps
        b.x, b.z = self.star['x'], self.star['z']; r.take_top_star(b)
        b.ws = None; r.star_tick()
        self.assertIsNone(self.star['carrier'])
        self.assertEqual(b.item, '', 'the item does not stay with the offline elf')

    def test_placing_at_the_tree_scores_once(self):
        r, (a, b, c) = self.r, self.ps
        b.x, b.z = self.star['x'], self.star['z']; r.take_top_star(b)
        b.x, b.z = 0., -30.; b.last_action = 0.
        r.action(b, 'interact')
        self.assertEqual(b.item, 'topstar', 'far from the tree nothing happens')
        at_tree(b); before = b.raw; b.last_action = 0.
        r.action(b, 'interact')
        self.assertEqual((b.item, b.raw - before, b.stats.get('topstars')), ('', TF['star'], 1))
        self.assertEqual(self.star['placed'], 'P1')
        self.assertEqual(r.events[-1], f'🌟 P1 setzt den Spitzenstern auf die Baumspitze! +{TF["star"]}')
        data = r.tree_data()
        self.assertEqual((data['star'], data['carrier'], data['placed']), (None, None, 'P1'))
        c.x, c.z, c.last_action = 0., 0., 0.
        self.assertFalse(r.take_top_star(c), 'a placed star stays on the tip')

    def test_results_clear_an_unplaced_star_and_its_carrier(self):
        r, (a, b, c) = self.r, self.ps
        b.x, b.z = self.star['x'], self.star['z']; r.take_top_star(b)
        r.update_phase(r.started + (s.CONTEST_END_US + 1) / s.CLOCK_SCALE)
        self.assertEqual(r.phase, 'results')
        self.assertIsNone(r.top_star)
        self.assertEqual(b.item, '')

    def test_a_placed_star_shines_through_the_results(self):
        r, (a, b, c) = self.r, self.ps
        b.x, b.z = self.star['x'], self.star['z']; r.take_top_star(b); at_tree(b); r.place_top_star(b, self.t)
        r.update_phase(r.started + (s.CONTEST_END_US + 1) / s.CLOCK_SCALE)
        snap = r.snapshot(r.started + (s.CONTEST_END_US + 2) / s.CLOCK_SCALE)
        self.assertEqual(snap['treeFest']['placed'], 'P1')
        self.assertEqual(snap['treeFest']['stage'], 3)

    def test_snapshot_fields(self):
        r = self.r
        snap = r.snapshot(self.t)
        self.assertEqual(set(snap['treeFest']), {'stage', 'stages', 'count', 'need', 'helpers', 'star', 'carrier', 'placed'})
        self.assertEqual(snap['treeFest']['helpers'], 1)
        self.assertEqual(snap['targets'], [])
        self.assertIsNone(snap['snowKing'])
        json.dumps(snap)


class Targets(unittest.TestCase):
    def setUp(self):
        random.seed(9)
        self.r, self.ps = room(2, 'snowballs')
        self.t0 = contest_start(self.r)

    def shot(self, shooter, x, z, y=1.2):
        self.r.shots += 1
        self.r.projectiles.append([self.r.shots, shooter.id, x, z, y, 0., 0., 2.1, 'snow', 0])

    def park(self):
        for i, p in enumerate(self.ps):
            p.x, p.z = -40. + 3 * i, -45.

    def test_count_scales_with_players(self):
        r = self.r
        self.assertEqual(r.target_count(), SF['targets'])
        self.assertEqual(len(r.targets), SF['targets'])
        for i in range(60):
            q = s.Player(f'Q{i}', None, WS()); r.players[q.id] = q
        self.assertEqual(r.target_count(), SF['maxTargets'])

    def test_targets_stand_in_the_ring_apart_and_outdoors(self):
        for seed in range(25):
            random.seed(seed); self.r.targets = []; self.r.fill_targets(self.t0)
            for i, q in enumerate(self.r.targets):
                with self.subTest(seed=seed, target=q):
                    self.assertTrue(SF['ring'][0] - .01 <= math.hypot(q[1], q[2]) <= SF['ring'][1] + .01)
                    self.assertFalse(s.blocked(q[1], q[2], 1.))
                    self.assertFalse(s.indoors(q[1], q[2]))
                    self.assertIn(q[3], ('elf', 'gold'))
                    for o in self.r.targets[i + 1:]:
                        self.assertGreaterEqual(math.hypot(q[1] - o[1], q[2] - o[2]), SF['gap'] - .01)

    def test_a_target_folds_away_exactly_at_its_deadline(self):
        r = self.r
        q = r.targets[0]; born = q[4]
        r.targets_tick(born + SF['life'] - 1e-3)
        self.assertIs(r.targets[0], q)
        r.targets_tick(born + SF['life'])
        new = r.targets[0]
        self.assertNotEqual(new[0], q[0])
        self.assertAlmostEqual(new[4], born + SF['life'] + .4)

    def test_hit_scores_and_the_target_pops_up_later_elsewhere(self):
        r, (a, b) = self.r, self.ps
        self.park()
        q = r.targets[0]; q[3] = 'gold'; t = self.t0 + 1
        self.shot(a, q[1], q[2])
        r.tick(t, .05)
        self.assertEqual(a.raw, SF['points']['gold'])
        self.assertEqual(a.stats.get('targets'), 1)
        self.assertNotIn(q, r.targets)
        new = next(o for o in r.targets if o[0] > q[0])
        self.assertAlmostEqual(new[4], t + SF['respawn'])
        self.assertEqual(r.sfx[-1][1], 'targethit')
        self.assertEqual(r.projectiles, [])

    def test_elf_target_points(self):
        r, (a, b) = self.r, self.ps
        self.park()
        q = r.targets[1]; q[3] = 'elf'
        self.shot(a, q[1], q[2]); r.tick(self.t0 + 1, .05)
        self.assertEqual(a.raw, SF['points']['elf'])

    def test_balls_above_the_target_and_hidden_targets_do_not_count(self):
        r, (a, b) = self.r, self.ps
        self.park()
        q = r.targets[0]
        self.shot(a, q[1], q[2], y=SF['height'] + .5); r.tick(self.t0 + 1, .05)
        self.assertEqual(a.raw, 0)
        r.projectiles = []
        q[4] = self.t0 + 5  # still folded down
        self.shot(a, q[1], q[2]); r.tick(self.t0 + 1.05, .05)
        self.assertEqual(a.raw, 0)

    def test_snapshot_sends_only_standing_targets_with_their_age(self):
        r = self.r
        t = self.t0 + 2
        r.targets[0][4] = t + 1
        snap = r.snapshot(t)
        ids = [q[0] for q in snap['targets']]
        self.assertNotIn(r.targets[0][0], ids)
        self.assertEqual(len(ids), len(r.targets) - 1)
        for q in snap['targets']:
            src = next(o for o in r.targets if o[0] == q[0])
            self.assertEqual(q[:4], src[:4])
            self.assertAlmostEqual(q[4], round(t - src[4], 2))
        self.assertIsNone(snap['treeFest'])
        json.dumps(snap)

    def test_pause_keeps_the_remaining_time(self):
        r = self.r
        born = [q[4] for q in r.targets]
        t = self.t0 + 3
        r.pause(t); r.resume(t + 20)
        for q, b in zip(r.targets, born):
            self.assertAlmostEqual(q[4], b + 20)

    def test_results_clear_targets_and_crown(self):
        r, (a, b) = self.r, self.ps
        a.raw = SF['king']; r.update_king(self.t0 + 1)
        r.update_phase(r.started + (s.CONTEST_END_US + 1) / s.CLOCK_SCALE)
        self.assertEqual((r.targets, r.snow_king), ([], None))


class SnowKing(unittest.TestCase):
    def setUp(self):
        self.r, self.ps = room(3, 'snowballs')
        self.r.targets = []
        self.t = contest_start(self.r) + 2

    def test_crown_needs_the_threshold(self):
        r, (a, b, c) = self.r, self.ps
        a.raw = SF['king'] - 1; r.update_king(self.t)
        self.assertIsNone(r.snow_king)
        a.raw = SF['king']; r.update_king(self.t)
        self.assertEqual(r.snow_king, a.id)
        self.assertEqual(r.events[-1], f'👑 P0 ist Schneeballkönig! Ein Treffer auf die Krone bringt +{SF["kingBonus"]}.')
        self.assertEqual(r.sfx[-1][1], 'crown')

    def test_a_tie_keeps_the_crown_more_points_take_it(self):
        r, (a, b, c) = self.r, self.ps
        a.raw = 40; r.update_king(self.t)
        b.raw = 40; r.update_king(self.t)
        self.assertEqual(r.snow_king, a.id)
        n = len(r.events)
        r.update_king(self.t)
        self.assertEqual(len(r.events), n, 'no repeated announcement')
        b.raw = 41; r.update_king(self.t)
        self.assertEqual(r.snow_king, b.id)

    def test_an_offline_king_loses_the_crown(self):
        r, (a, b, c) = self.r, self.ps
        a.raw, b.raw = 50, 35; r.update_king(self.t)
        a.ws = None; r.update_king(self.t)
        self.assertEqual(r.snow_king, b.id)
        b.ws = None; c.raw = 0; r.update_king(self.t)
        self.assertIsNone(r.snow_king)

    def hit(self, shooter, victim, t):
        self.r.shots += 1
        self.r.projectiles.append([self.r.shots, shooter.id, victim.x, victim.z, victim.y + 1, 0., 0., 2.1, 'snow', 0])
        self.r.tick(t, .05)

    def test_a_hit_on_the_king_pays_the_bonus(self):
        r, (a, b, c) = self.r, self.ps
        a.x, a.z, b.x, b.z, c.x, c.z = 0., -30., 6., -30., -6., -30.
        a.raw = 60; r.update_king(self.t)
        self.hit(b, a, self.t + .1)
        self.assertEqual(b.raw, SF['hit'] + SF['kingBonus'])
        self.assertEqual((b.stats.get('hits'), b.stats.get('kinghits')), (1, 1))
        self.assertIn('crown', [e[1] for e in r.sfx])
        self.hit(b, c, self.t + .2)
        self.assertEqual(b.raw, 2 * SF['hit'] + SF['kingBonus'])
        self.assertEqual(b.stats.get('kinghits'), 1)

    def test_team_mates_never_score_on_their_king(self):
        r, (a, b, c) = self.r, self.ps
        a.x, a.z, b.x, b.z = 0., -30., 6., -30.
        a.team = b.team = 'red'
        a.raw = 60; r.update_king(self.t)
        self.hit(b, a, self.t + .1)
        self.assertEqual(b.raw, 0)
        self.assertIsNone(b.stats.get('kinghits'))


class Honours(unittest.TestCase):
    def test_new_awards(self):
        keys = [row[0] for row in s.AWARDS]
        # 23 rows up to rc.14; rc.15 adds comets, chests, runlap and hurdles (tests/test_rc15.py),
        # rc.16 adds forts, speedy and bullseyes (tests/test_rc16.py), rc.17 sledspeed (tests/test_rc17.py).
        self.assertEqual(len(keys), 31)
        self.assertEqual(len(set(keys)), 31)
        rows = {row[0]: row for row in s.AWARDS}
        self.assertEqual(rows['topstars'][1:3], ('🌟', 'Spitzenstern-Bringer'))
        self.assertEqual(rows['targets'][1:3], ('🎯', 'Zielscheiben-Ass'))
        self.assertEqual(rows['kinghits'], ('kinghits', '👑', 'Königsjäger', 'max', '{} Treffer am König', '{} Treffer am König'))

    def test_award_rows_for_the_new_stats(self):
        r, (a, b) = room(2, 'snowballs')
        a.count('targets', 3); b.count('targets'); b.count('kinghits', 2); a.count('topstars')
        awards = {row[1]: row for row in r.compute_awards()}
        self.assertEqual(awards['Zielscheiben-Ass'][2], ['P0'])
        self.assertEqual(awards['Königsjäger'][2:], [['P1'], '2 Treffer am König'])
        self.assertEqual(awards['Spitzenstern-Bringer'][2], ['P0'])


class ClientParity(unittest.TestCase):
    def test_sounds_exist_in_the_client(self):
        sfx = (ROOT / 'public/sfx.js').read_text(encoding='utf-8')
        server = (ROOT / 'server.py').read_text(encoding='utf-8')
        for kind in ('targethit', 'treestage', 'crown'):
            with self.subTest(kind=kind):
                self.assertIn(f"self.sound('{kind}'", server)
                self.assertIn(f' {kind}:[', sfx)

    def test_client_knows_the_top_star_item(self):
        plaza = (ROOT / 'public/plaza.js').read_text(encoding='utf-8')
        self.assertIn("item==='topstar'?'Spitzenstern 🌟'", plaza)
        game = (ROOT / 'public/game.js').read_text(encoding='utf-8')
        self.assertIn("item==='topstar'?'tree'", game)


if __name__ == '__main__':
    unittest.main()
