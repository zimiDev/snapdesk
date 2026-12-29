import math
import random
import unittest

from snapdesk import model
from snapdesk.detector import BLOCK, RATE, Detector, Trigger


def noise(seconds, level=0.003):
    return [random.gauss(0, level) for _ in range(int(seconds * RATE))]


def burst(freq, decay, amp=0.5, seconds=0.4):
    return [amp * math.sin(2 * math.pi * freq * i / RATE) * math.exp(-i / RATE / decay)
            for i in range(int(seconds * RATE))]


def count(sound, listener=None):
    signal = noise(1.0) + sound + noise(0.5)
    listener = listener or Detector()
    return sum(listener.feed(signal[i:i + BLOCK])
               for i in range(0, len(signal) - BLOCK + 1, BLOCK))


def click():
    return burst(2500, 0.012)


class DetectorTest(unittest.TestCase):
    def setUp(self):
        random.seed(1)

    def test_short_bright_click_is_a_snap(self):
        self.assertEqual(count(click()), 1)

    def test_low_thump_is_not(self):
        self.assertEqual(count(burst(150, 0.012)), 0)

    def test_sustained_tone_is_not(self):
        self.assertEqual(count(burst(2500, 1.0)), 0)

    def test_background_noise_is_not(self):
        self.assertEqual(count(noise(2.0, 0.02)), 0)

    def test_second_snap_inside_cooldown_is_ignored(self):
        self.assertEqual(count(click() + click()), 1)

    def test_double_mode_ignores_one_snap(self):
        self.assertEqual(count(click(), Trigger(double=True)), 0)

    def test_double_mode_fires_once_for_two_quick_snaps(self):
        self.assertEqual(count(click() + click(), Trigger(double=True)), 1)

    def test_double_mode_ignores_snaps_far_apart(self):
        self.assertEqual(count(click() + noise(1.5) + click(), Trigger(double=True)), 0)


class ModelTest(unittest.TestCase):
    def test_learns_to_tell_two_kinds_of_click_apart(self):
        random.seed(2)

        def sound(freq, decay):
            wave = burst(freq * random.uniform(0.9, 1.1), decay, random.uniform(0.2, 0.8), 0.12)
            return [a + b for a, b in zip(wave, noise(0.12, 0.01))]

        snaps = [model.features(sound(2500, 0.006)) for _ in range(20)]
        claps = [model.features(sound(1200, 0.025)) for _ in range(20)]
        fitted = model.train(snaps[:15] + claps[:15], [1] * 15 + [0] * 15)
        self.assertTrue(all(model.score(fitted, r) > 0.7 for r in snaps[15:]))
        self.assertTrue(all(model.score(fitted, r) < 0.3 for r in claps[15:]))


if __name__ == '__main__':
    unittest.main()
