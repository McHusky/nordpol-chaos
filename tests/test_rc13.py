"""rc.13 regression tests: the bakery ("Backstube": doughs, cutters, ovens with bake times,
toppings, orders) and the factory ("Werkstatt": toy kinds, broken toys, repair bench, paper
colours, wish list).

Every time is an explicit deadline relative to a fixed start, never now(): the clock
boundary harness pins server.now() to adversarial constants (tests/clock_boundaries.py)."""
import collections, json, math, random, re, unittest
from pathlib import Path
import server as s

ROOT = Path(__file__).resolve().parents[1]
T = 1000.0  # a fixed moment for the bake deadlines


class WS:
    closed = False


def room(n=2, game='cookies'):
    """A room in the contest of `game` with n players (orders filled for the bakery/factory)."""
    players = [s.Player(f'P{i}', None, WS()) for i in range(n)]
    r = s.Room('ABCDE', players[0], 30)
    for p in players[1:]:
        r.players[p.id] = p
    r.mode = 'custom'; r.playlist = [game]; r.start(30)
    r.update_phase(r.started + s.FREE_US / s.CLOCK_SCALE + .01)
    assert (r.phase, r.game) == ('contest', game)
    return r, players


def at(p, key, dx=0., dz=0.):
    x, z, _ = s.STATIONS[key]; p.x, p.z = x + dx, z + dz


def finish_work(r, p):
    """Run the timed job to its end in one step (the station must still be in reach)."""
    r.advance_work(p, p.work)


class BakeryLayout(unittest.TestCase):
    def test_stations_inside_their_building_and_apart(self):
        for game, keys, building in (('cookies', [*s.DOUGHS, *s.CUTTERS, *s.OVENS, *s.TOPPINGS, *s.COUNTERS], 'bakery'),
                                     ('gifts', [*s.PAPERS, *s.REPAIRS, 'delivery_red', 'delivery_green', 'delivery_blue'], 'factory')):
            b = next(b for b in s.WORLD['buildings'] if b[0] == building)
            for k in keys:
                x, z, r = s.STATIONS[k]
                with self.subTest(station=k):
                    self.assertLess(abs(x - b[1]) + r, b[3] / 2 + r)  # centre inside the walls
                    self.assertLess(abs(z - b[2]), b[4] / 2)
            for i, a in enumerate(keys):
                for c in keys[i + 1:]:
                    (x1, z1, r1), (x2, z2, r2) = s.STATIONS[a], s.STATIONS[c]
                    with self.subTest(pair=(a, c)):
                        self.assertGreaterEqual(math.hypot(x1 - x2, z1 - z2), r1 + r2, 'two stations would share one E')

    def test_numbers_come_from_the_world_layout(self):
        self.assertEqual(s.BAKERY, json.loads((ROOT / 'public/world-layout.json').read_text(encoding='utf-8'))['bakery'])
        self.assertLess(s.BAKERY['pale'], s.BAKERY['golden'])
        self.assertLess(s.BAKERY['golden'], s.BAKERY['burnt'])
        self.assertEqual(set(s.CUTTERS.values()), set(s.BAKERY['shapes']))
        self.assertEqual(set(s.DOUGHS.values()), set(s.BAKERY['doughs']))
        self.assertEqual(set(s.PAPERS.values()), set(s.CARGO_COLORS))
        for word in [*s.BAKERY['doughs'], *s.BAKERY['shapes'], *s.BAKERY['toppings'], *s.FACTORY['kinds'], *s.CARGO_COLORS]:
            self.assertIn(word, s.RECIPE_NAMES)

    def test_order_names_are_german(self):
        self.assertEqual(s.order_name(['ginger', 'star', 'icing']), 'Lebkuchen-Stern mit Zuckerguss')
        self.assertEqual(s.order_name(['butter', 'heart', '']), 'Butter-Herz')
        self.assertEqual(s.order_name(['rocket', 'blue']), 'Rakete in Blau')


class Bakery(unittest.TestCase):
    def setUp(self):
        self.r, (self.p, self.q) = room()
        self.r.orders = []

    def test_two_doughs(self):
        at(self.p, 'flour'); self.assertTrue(self.r.bakery_interact(self.p, T)); self.assertEqual(self.p.item, 'dough-butter')
        at(self.q, 'spice'); self.r.bakery_interact(self.q, T); self.assertEqual(self.q.item, 'dough-ginger')
        at(self.p, 'spice'); self.assertFalse(self.r.bakery_interact(self.p, T)); self.assertEqual(self.p.item, 'dough-butter')
        self.p.x, self.p.z = -34, -16  # middle of the room: nothing in reach
        self.p.item = ''; self.assertFalse(self.r.bakery_interact(self.p, T)); self.assertEqual(self.p.item, '')

    def test_cutting_is_timed_work_at_the_cutter(self):
        self.p.item = 'dough-ginger'; at(self.p, 'cut_heart')
        self.assertTrue(self.r.bakery_interact(self.p, T)); self.assertEqual((self.p.work, self.p.work_station), (s.BAKERY['cut'], 'cut_heart'))
        self.assertFalse(self.r.bakery_interact(self.p, T), 'a second E does not restart the job')
        self.r.advance_work(self.p, s.BAKERY['cut'] - .01); self.assertEqual(self.p.item, 'dough-ginger')
        self.r.advance_work(self.p, .01); self.assertEqual((self.p.item, self.p.work), ('dough-ginger-heart', 0))
        self.assertFalse(self.r.bakery_interact(self.p, T), 'cut dough is not cut again')
        # Leaving the cutter cancels the job.
        self.q.item = 'dough-butter'; at(self.q, 'cut_star'); self.r.bakery_interact(self.q, T)
        self.q.x, self.q.z = -34, -16; self.r.advance_work(self.q, 1.); self.assertEqual((self.q.item, self.q.work), ('dough-butter', 0))

    def test_only_cut_dough_goes_into_the_oven_two_trays_per_baker(self):
        at(self.p, 'oven2'); self.p.item = 'dough-butter'
        self.assertFalse(self.r.bakery_interact(self.p, T)); self.assertEqual(self.r.trays, [])
        for i, shape in enumerate(('star', 'tree')):
            self.p.item = 'dough-butter-' + shape; self.assertTrue(self.r.bakery_interact(self.p, T + i))
        self.assertEqual([q[1:] for q in self.r.trays], [[self.p.id, 'oven2', 'butter', 'star', T], [self.p.id, 'oven2', 'butter', 'tree', T + 1]])
        self.p.item = 'dough-ginger-heart'; self.assertFalse(self.r.bakery_interact(self.p, T + 2)); self.assertEqual(self.p.item, 'dough-ginger-heart')
        at(self.q, 'oven2'); self.q.item = 'dough-ginger-heart'; self.assertTrue(self.r.bakery_interact(self.q, T + 2))
        self.assertEqual(len(self.r.trays), 3)
        self.assertEqual([e[1] for e in self.r.sfx], ['clank'] * 3)

    def test_bake_deadlines_are_exact(self):
        tray = [1, self.p.id, 'oven', 'butter', 'star', T]
        b = s.BAKERY
        for dt, quality in ((0, ''), (b['pale'] - 1e-6, ''), (b['pale'], 'pale'), (b['golden'] - 1e-6, 'pale'), (b['golden'], 'golden'),
                            (b['burnt'] - 1e-6, 'golden'), (b['burnt'], 'burnt'), (600, 'burnt')):
            with self.subTest(dt=dt):
                self.assertEqual(self.r.tray_quality(tray, T + dt), quality)

    def test_take_out_the_oldest_own_tray_of_this_oven(self):
        self.r.trays = [[1, self.p.id, 'oven', 'butter', 'star', T], [2, self.p.id, 'oven3', 'ginger', 'tree', T - 20],
                        [3, self.q.id, 'oven', 'ginger', 'heart', T - 30], [4, self.p.id, 'oven', 'ginger', 'heart', T + 2]]
        at(self.p, 'oven')
        self.assertFalse(self.r.bakery_interact(self.p, T + s.BAKERY['pale'] - .01), 'raw trays stay in')
        self.assertTrue(self.r.bakery_interact(self.p, T + s.BAKERY['golden']))
        self.assertEqual(self.p.item, 'cookie-butter-star-golden')
        self.assertEqual([q[0] for q in self.r.trays], [2, 3, 4], 'the other oven and the other baker keep theirs')
        self.assertFalse(self.r.bakery_interact(self.p, T + s.BAKERY['golden']), 'hands full')
        self.p.item = ''
        self.assertTrue(self.r.bakery_interact(self.p, T + 2 + s.BAKERY['pale'])); self.assertEqual(self.p.item, 'cookie-ginger-heart-pale')

    def test_toppings_only_once_and_never_on_burnt(self):
        at(self.p, 'icing'); self.p.item = 'cookie-ginger-star-golden'
        self.assertTrue(self.r.bakery_interact(self.p, T)); finish_work(self.r, self.p); self.assertEqual(self.p.item, 'cookie-ginger-star-golden-icing')
        at(self.p, 'sprinkles'); self.assertFalse(self.r.bakery_interact(self.p, T)); self.assertEqual(self.p.work, 0)
        self.p.item = 'cookie-butter-heart-pale'; self.assertTrue(self.r.bakery_interact(self.p, T)); finish_work(self.r, self.p)
        self.assertEqual(self.p.item, 'cookie-butter-heart-pale-sprinkles')
        self.p.item = 'cookie-butter-heart-burnt'; self.assertFalse(self.r.bakery_interact(self.p, T)); self.assertEqual(self.p.item, 'cookie-butter-heart-burnt')

    def test_points_for_quality_topping_and_orders(self):
        b = s.BAKERY
        cases = [('cookie-butter-star-golden', [], b['points']['golden']),
                 ('cookie-butter-star-pale', [], b['points']['pale']),
                 ('cookie-butter-star-burnt', [[7, 'butter', 'star', '']], b['points']['burnt']),
                 ('cookie-ginger-tree-golden-icing', [], b['points']['golden'] + b['decorated']),
                 ('cookie-ginger-tree-golden-icing', [[7, 'ginger', 'tree', 'icing']], b['points']['golden'] + b['decorated'] + b['order']),
                 ('cookie-ginger-tree-pale-icing', [[7, 'ginger', 'tree', 'icing']], b['points']['pale'] + b['decorated'] + b['orderPale']),
                 ('cookie-ginger-tree-golden', [[7, 'ginger', 'tree', 'icing']], b['points']['golden']),
                 ('cookie-ginger-tree-golden-icing', [[7, 'ginger', 'tree', '']], b['points']['golden'] + b['decorated'])]
        self.assertEqual(cases[4][2], 40)
        for item, orders, points in cases:
            with self.subTest(item=item, orders=orders):
                self.p.raw = 0; self.p.item = item; self.r.orders = [list(o) for o in orders]; at(self.p, 'cookies2')
                self.assertTrue(self.r.bakery_interact(self.p, T))
                self.assertEqual((self.p.raw, self.p.item), (points, ''))

    def test_an_order_is_used_once_and_replaced(self):
        random.seed(3)
        self.r.orders = [[1, 'ginger', 'tree', 'icing'], [2, 'ginger', 'tree', 'icing'], [3, 'butter', 'star', '']]
        self.p.item = 'cookie-ginger-tree-golden-icing'; at(self.p, 'cookies')
        self.r.bakery_interact(self.p, T)
        self.assertEqual([o[0] for o in self.r.orders][:2], [2, 3], 'the oldest matching order is taken')
        self.assertEqual(len(self.r.orders), 3)
        self.assertNotIn(tuple(self.r.orders[2][1:]), {tuple(o[1:]) for o in self.r.orders[:2]}, 'the new order differs from the open ones')
        self.assertGreater(self.r.orders[2][0], 3, 'fresh order id')
        self.assertEqual((self.p.stats['orders'], self.p.stats['cookies']), (1, 1))
        self.assertTrue(self.r.events[-1].startswith('🧾 P0 liefert die Bestellung: Lebkuchen-Tanne mit Zuckerguss'))
        self.assertEqual(self.r.sfx[-1][1], 'order')

    def test_stretch_doubles_all_bakery_points(self):
        self.r.stretch = True; self.r.orders = [[1, 'butter', 'heart', 'sprinkles']]
        self.p.item = 'cookie-butter-heart-golden-sprinkles'; at(self.p, 'cookies'); self.r.bakery_interact(self.p, T)
        self.assertEqual(self.p.raw, 2 * 40)

    def test_pause_freezes_the_ovens(self):
        r, p = self.r, self.p
        t0 = r.started  # resume() shifts r.started as well, so keep the old start
        r.trays = [[1, p.id, 'oven', 'butter', 'star', t0 + 31]]
        self.assertTrue(r.pause(t0 + 33))
        self.assertTrue(r.resume(t0 + 43))
        self.assertAlmostEqual(r.trays[0][5], t0 + 41, places=5)
        self.assertEqual(r.tray_quality(r.trays[0], t0 + 41 + s.BAKERY['pale'] - .01), '')
        self.assertEqual(r.tray_quality(r.trays[0], t0 + 41 + s.BAKERY['pale']), 'pale')

    def test_orders_fill_up_unique_and_scale_with_players(self):
        for n, want in ((1, 3), (11, 3), (12, 4), (24, 5), (100, 8)):
            with self.subTest(players=n):
                r, _ = room(n)
                self.assertEqual(len(r.orders), want)
                self.assertEqual(len({tuple(o[1:]) for o in r.orders}), want)
                self.assertEqual(sorted(o[0] for o in r.orders), [o[0] for o in r.orders])
                for o in r.orders:
                    self.assertIn(o[1], s.BAKERY['doughs']); self.assertIn(o[2], s.BAKERY['shapes']); self.assertIn(o[3], ('', *s.TOPPINGS))

    def test_late_joiners_get_more_orders_in_the_tick(self):
        r = self.r; self.assertEqual(len(r.orders), 0)
        r.tick(r.started + 32, .05); self.assertEqual(len(r.orders), 3)
        for i in range(10):
            p = s.Player(f'L{i}', None, WS()); r.players[p.id] = p
        r.tick(r.started + 32.05, .05); self.assertEqual(len(r.orders), 4)

    def test_round_end_and_next_round_clear_trays_and_orders(self):
        r, p = self.r, self.p
        r.trays = [[1, p.id, 'oven', 'butter', 'star', T]]; r.orders = [[1, 'butter', 'star', '']]
        r.update_phase(r.started + (s.CONTEST_END_US + 1) / s.CLOCK_SCALE)
        self.assertEqual((r.phase, r.trays), ('results', []))
        snap = r.snapshot(r.started + (s.CONTEST_END_US + 1) / s.CLOCK_SCALE)
        self.assertEqual(snap['orders'], [], 'no orders outside the contest')
        r.update_phase(r.started + s.ROUND_US / s.CLOCK_SCALE + .01)
        self.assertEqual((r.trays, r.orders), ([], []))

    def test_progress_has_own_trays_only_for_bakers(self):
        r, p = self.r, self.p
        r.trays = [[1, p.id, 'oven3', 'ginger', 'tree', r.started + 31], [2, p.id, 'oven', 'butter', 'star', r.started + 33]]
        snap = r.snapshot(r.started + 36.04)
        self.assertEqual(snap['progress'], {p.id: [[2, 1, 2, 5.0], [0, 0, 0, 3.0]]})
        self.assertEqual(snap['orders'], r.orders)
        json.dumps(snap)


class Factory(unittest.TestCase):
    def setUp(self):
        self.r, (self.p, self.q) = room(game='gifts')
        self.r.orders = []

    def test_belt_toys_have_kinds_and_some_are_broken(self):
        random.seed(13); kinds = collections.Counter(); broken = 0
        for _ in range(1000):
            self.r.belt_items = []; self.r.add_belt_item(0, 26.45, -29)
            _, lane, x, z, kind, flag = self.r.belt_items[0]; kinds[kind] += 1; broken += flag
            self.assertIn(flag, (0, 1))
        self.assertEqual(set(kinds), set(s.FACTORY['kinds']))
        self.assertTrue(100 <= broken <= 200, broken)

    def test_pickup_keeps_the_broken_flag(self):
        self.r.belt_items = [[1, 0, 34, -29, 'teddy', 1]]; self.p.x, self.p.z = 34, -27
        self.assertTrue(self.r.factory_interact(self.p, T)); self.assertEqual(self.p.item, 'toy-teddy-broken')
        self.assertFalse(self.r.factory_interact(self.q, T))

    def test_broken_toys_are_repaired_before_packing(self):
        self.p.item = 'toy-rocket-broken'; at(self.p, 'wrap_green')
        self.assertFalse(self.r.factory_interact(self.p, T)); self.assertEqual(self.p.work, 0)
        for bench in s.REPAIRS:
            with self.subTest(bench=bench):
                self.p.item = 'toy-rocket-broken'; self.p.raw = 0; at(self.p, bench)
                self.assertTrue(self.r.factory_interact(self.p, T)); self.assertEqual(self.p.work, s.FACTORY['repair'])
                self.r.advance_work(self.p, s.FACTORY['repair'] - .01); self.assertEqual(self.p.item, 'toy-rocket-broken')
                self.r.advance_work(self.p, .01); self.assertEqual((self.p.item, self.p.raw), ('toy-rocket', s.FACTORY['fixed']))
        self.assertEqual(self.p.stats['repairs'], 2)
        self.assertEqual(self.r.sfx[-1][1], 'repair')
        at(self.p, 'repair'); self.assertFalse(self.r.factory_interact(self.p, T), 'a whole toy needs no repair')

    def test_the_packing_table_decides_the_paper(self):
        for station, color in s.PAPERS.items():
            with self.subTest(station=station):
                self.p.item = 'toy-train'; at(self.p, station)
                self.assertTrue(self.r.factory_interact(self.p, T)); finish_work(self.r, self.p)
                self.assertEqual(self.p.item, f'gift-{color}-train')

    def test_delivery_by_paper_and_wish_bonus(self):
        f = s.FACTORY
        self.p.item = 'gift-blue-robot'; at(self.p, 'delivery_red')
        self.assertFalse(self.r.factory_interact(self.p, T)); self.assertEqual((self.p.raw, self.p.item), (0, 'gift-blue-robot'))
        at(self.p, 'delivery_blue'); self.assertTrue(self.r.factory_interact(self.p, T)); self.assertEqual(self.p.raw, f['points'])
        random.seed(5)
        self.r.orders = [[1, 'robot', 'green'], [2, 'robot', 'blue'], [3, 'teddy', 'red']]
        self.p.raw = 0; self.p.item = 'gift-blue-robot'; self.assertTrue(self.r.factory_interact(self.p, T))
        self.assertEqual(self.p.raw, f['points'] + f['wish'])
        self.assertEqual([o[1:] for o in self.r.orders[:2]], [['robot', 'green'], ['teddy', 'red']])
        self.assertEqual(len(self.r.orders), 3)
        self.assertEqual((self.p.stats['wishes'], self.p.stats['gifts']), (1, 2))
        self.assertTrue(self.r.events[-1].startswith('📜 P0 erfüllt einen Wunsch: Roboter in Blau'))

    def test_interaction_only_inside_the_factory(self):
        self.r.belt_items = [[1, 0, 34, -29, 'teddy', 0]]; self.p.x, self.p.z = 34, -10
        self.assertFalse(self.r.factory_interact(self.p, T)); self.assertEqual(self.p.item, '')

    def test_wish_list_scales_and_stays_unique(self):
        for n, want in ((3, 3), (12, 4), (100, 8)):
            with self.subTest(players=n):
                r, _ = room(n, 'gifts')
                self.assertEqual(len(r.orders), want)
                self.assertEqual(len({tuple(o[1:]) for o in r.orders}), want)
                for o in r.orders:
                    self.assertIn(o[1], s.FACTORY['kinds']); self.assertIn(o[2], s.CARGO_COLORS)

    def test_snapshot_belt_rows_carry_kind_and_broken(self):
        self.r.belt_items = [[9, 1, 30.123, -21, 'rocket', 1]]
        snap = self.r.snapshot(self.r.started + 32)
        self.assertEqual(snap['belt'], [[9, 1, 30.12, -21, 'rocket', 1]])
        self.assertEqual(snap['orders'], self.r.orders)


class Honours(unittest.TestCase):
    def test_new_categories_for_orders_wishes_and_repairs(self):
        keys = [a[0] for a in s.AWARDS]
        for k in ('orders', 'wishes', 'repairs'):
            self.assertIn(k, keys)
        self.assertEqual(len(keys), len(set(keys)))
        r, (p, q) = room()
        p.stats = {'orders': 3, 'repairs': 1}; q.stats = {'wishes': 2}
        r.capture_final()
        found = {row[1]: row for row in r.final_awards}
        self.assertEqual(found['Meisterbäckerei'], ['🧾', 'Meisterbäckerei', ['P0'], '3 Bestellungen'])
        self.assertEqual(found['Wunscherfüller'], ['📜', 'Wunscherfüller', ['P1'], '2 Wünsche'])
        self.assertEqual(found['Reparatur-Genie'], ['🔧', 'Reparatur-Genie', ['P0'], '1 Reparatur'])


class ClientParity(unittest.TestCase):
    def test_workshop_module_reads_the_same_stations(self):
        js = (ROOT / 'public/workshop.js').read_text(encoding='utf-8')
        self.assertIn("OVENS=Object.freeze(['oven','oven2','oven3'])", js)
        for k, v in s.DOUGHS.items():
            self.assertIn(f'{k}:\'{v}\'', js)
        for k, v in s.CUTTERS.items():
            self.assertIn(f'{k}:\'{v}\'', js)
        self.assertEqual(tuple(re.search(r"OVENS=Object\.freeze\(\[([^\]]*)\]", js).group(1).replace("'", '').split(',')), s.OVENS)
