"""Deterministic regression tests for the match clock and pause/resume."""
import unittest
from unittest.mock import patch
import server as s


class WS:
    closed = False


class MatchClock(unittest.TestCase):
    def room_at(self, start, duration=30):
        p = s.Player('Clock', '#d44e47', WS())
        room = s.Room('CLOCK', p, duration)
        with patch.object(s, 'now', return_value=start):
            room.start(duration)
        return room

    def test_exact_pause_and_resume_at_problematic_clock_values(self):
        for start in (0.1, 10.1, 123.456789, 4026.4585585948475, 1_000_000.123456):
            with self.subTest(start=start):
                room = self.room_at(start)
                room.update_phase(start + 40)
                self.assertTrue(room.pause(start + 42))
                before = room.snapshot(start + 42)
                self.assertEqual((before['remaining'], before['phaseRemaining']), (1758, 238))
                frozen = room.snapshot(start + 900)
                self.assertEqual((frozen['remaining'], frozen['phaseRemaining']), (1758, 238))
                self.assertTrue(room.resume(start + 900))
                after = room.snapshot(start + 900)
                self.assertEqual((after['remaining'], after['phaseRemaining']), (1758, 238))
                room.update_phase(start + 900)
                self.assertEqual(room.snapshot(start + 900)['phaseRemaining'], 238)
                room.update_phase(start + 1138)
                self.assertEqual(room.phase, 'results')

    def test_repeated_fractional_pauses_preserve_clock(self):
        room = self.room_at(123.456789, 240)
        t = 123.456789 + 42.375
        room.update_phase(t)
        expected = (14358, 238)
        for i in range(200):
            self.assertTrue(room.pause(t))
            self.assertFalse(room.pause(t + 1))
            t += 858.123456
            frozen = room.snapshot(t)
            self.assertEqual((frozen['remaining'], frozen['phaseRemaining']), expected)
            self.assertTrue(room.resume(t))
            self.assertFalse(room.resume(t))
            room.update_phase(t)
            after = room.snapshot(t)
            self.assertEqual((after['remaining'], after['phaseRemaining']), expected)
        room.update_phase(t + .625)
        self.assertEqual(room.snapshot(t + .625)['phaseRemaining'], 237)

    def test_exact_boundaries_all_durations(self):
        for duration in s.DURATIONS:
            with self.subTest(duration=duration):
                t = 123.456789
                room = self.room_at(t, duration)
                for elapsed, phase, seconds in ((0, 'free', 30), (30, 'contest', 250),
                        (280, 'results', 20), (300, 'free', 30)):
                    room.update_phase(t + elapsed)
                    self.assertEqual(room.phase, phase)
                    self.assertEqual(room.snapshot(t + elapsed)['phaseRemaining'], seconds)
                room.update_phase(t + duration * 60 - .000001)
                self.assertNotEqual(room.phase, 'final')
                self.assertEqual(room.snapshot(t + duration * 60 - .000001)['remaining'], 1)
                room.update_phase(t + duration * 60)
                self.assertEqual(room.phase, 'final')
                self.assertEqual(room.snapshot(t + duration * 60)['remaining'], 0)

    def test_countdown_fractional_seconds(self):
        t = 123.456789
        room = self.room_at(t)
        for elapsed, seconds in ((41.999999, 239), (42, 238), (42.000001, 238), (43, 237)):
            room.update_phase(t + elapsed)
            self.assertEqual(room.snapshot(t + elapsed)['phaseRemaining'], seconds)

    def test_quiz_exact_question_boundaries(self):
        t = 123.456789
        room = self.room_at(t)
        room.mode = 'custom'
        room.playlist = ['quiz']
        with patch.object(s, 'now', return_value=t):
            room.start(30)
        room.update_phase(t)
        for i in range(5):
            room.update_phase(t + 30 + 50 * i)
            self.assertEqual(room.quiz_index, i)


if __name__ == '__main__':
    unittest.main()
