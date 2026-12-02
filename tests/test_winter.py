"""rc.7 regression tests: quiz pool, shuffled answers and solution reveal."""
import unittest
import server as s


class WS:
    closed = False


class WinterQuiz(unittest.TestCase):
    def setUp(self):
        self.p = s.Player('A', '#d44e47', WS())
        self.r = s.Room('ABCDE', self.p, 30)

    def test_pool_is_large_and_well_formed(self):
        self.assertGreaterEqual(len(s.QUIZ), 100)
        self.assertEqual(len({q[0] for q in s.QUIZ}), len(s.QUIZ))
        for text, answers, correct in s.QUIZ:
            self.assertEqual(len(answers), 3, text)
            self.assertEqual(len(set(answers)), 3, text)
            self.assertIn(correct, (0, 1, 2), text)
            self.assertTrue(all(0 < len(a) <= 40 for a in answers), text)
            self.assertLessEqual(len(text), 110, text)

    def test_no_repeats_within_a_match(self):
        self.r.mode = 'custom'; self.r.playlist = ['quiz']; self.r.start(240)
        seen = []
        for _ in range(len(s.QUIZ) // 5):
            self.r.pick_quiz(); seen.extend(self.r.quiz_order)
        self.assertEqual(len(seen), len(set(seen)))
        # Pool exhausted: it refills instead of failing.
        self.r.pick_quiz(); self.assertEqual(len(self.r.quiz_order), 5)
        self.r.reset(); self.assertEqual(self.r.quiz_seen, set())

    def test_shuffled_answers_score_the_presented_choice(self):
        q = 0
        self.r.phase = 'contest'; self.r.game = 'quiz'; self.r.quiz_order = [q, 1, 2, 3, 4]; self.r.quiz_index = 0
        self.r.quiz_perm = {q: [2, 0, 1]}
        answers = self.r.quiz_answers(q)
        self.assertEqual(sorted(answers), sorted(s.QUIZ[q][1]))
        correct = self.r.quiz_correct(q)
        self.assertEqual(answers[correct], s.QUIZ[q][1][s.QUIZ[q][2]])
        x, z = s.STATIONS[s.QUIZ_STATIONS[correct]][:2]
        self.p.x, self.p.z = x, z; self.p.last_action = -100
        self.r.action(self.p, 'interact')
        self.assertEqual(self.p.raw, 20)

    def test_snapshot_hides_solution_until_next_question(self):
        self.r.mode = 'custom'; self.r.playlist = ['quiz']; self.r.start(30)
        t = self.r.started + 31; self.r.update_phase(t)
        snap = self.r.snapshot(t)
        self.assertIsNotNone(snap['quiz']); self.assertIsNone(snap['quizReveal'])
        self.assertNotIn('correct', snap['quiz']); self.assertNotIn('choice', snap['quiz'])
        t2 = self.r.started + 30 + 50 + 1; self.r.update_phase(t2)
        snap = self.r.snapshot(t2)
        self.assertEqual(snap['quiz']['index'], 1)
        reveal = snap['quizReveal']; q = self.r.quiz_order[0]
        self.assertEqual(reveal['index'], 0)
        self.assertEqual(reveal['answer'], s.QUIZ[q][1][s.QUIZ[q][2]])


if __name__ == '__main__':
    unittest.main()
