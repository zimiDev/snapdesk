import threading
import unittest
from unittest import mock

from snapdesk import dust


class FakeSystem:
    def __init__(self):
        self.min = {1: False, 2: False}

    def windows(self):
        return [w for w, m in self.min.items() if not m]

    def capture(self, window):
        return (0, 0, 1, 1, bytes(4))

    def alive(self, window):
        return window in self.min

    def minimised(self, window):
        return self.min[window]

    def minimise(self, window):
        self.min[window] = True

    def restore(self, window):
        self.min[window] = False


class FakeOverlay:
    fail = False

    def __init__(self):
        self.runs, self.shown = [], False

    def show(self, shots, progress):
        self.shown = True

    def animate(self, count, start, end):
        if self.fail:
            raise RuntimeError('boom')
        self.runs.append((count, start, end))

    def hide(self):
        self.shown = False


class DustTest(unittest.TestCase):
    def setUp(self):
        patch = mock.patch.object(dust, "SETTLE", 0)
        patch.start()
        self.addCleanup(patch.stop)
        self.system, self.overlay = FakeSystem(), FakeOverlay()
        self.sounds = []
        self.desktop = dust.Desktop(self.system, self.overlay, play=self.sounds.append)

    def test_snap_then_snap_again_restores(self):
        self.desktop.toggle()
        self.assertEqual(self.system.windows(), [])
        self.desktop.toggle()
        self.assertEqual(self.system.windows(), [1, 2])
        self.assertEqual(self.overlay.runs, [(2, 0.0, 1.0), (2, 1.0, 0.0)])
        self.assertFalse(self.overlay.shown)
        self.assertEqual(self.sounds, ["snap", "restore"])

    def test_windows_return_even_if_drawing_fails(self):
        self.desktop.toggle()
        self.overlay.fail = True
        with self.assertRaises(RuntimeError):
            self.desktop.toggle()
        self.assertEqual(self.system.windows(), [1, 2])
        self.assertFalse(self.overlay.shown)

    def test_top_window_goes_first_and_returns_last(self):
        self.assertEqual(dust.delays(1), [0.0])
        self.assertEqual(dust.delays(3), [0.0, 0.35, 0.7])
        self.assertEqual(dust.delays(3, backwards=True), [0.7, 0.35, 0.0])
        self.assertLessEqual(max(dust.delays(40)), dust.SPREAD + 1e-9)

    def test_worker_falls_back_without_graphics(self):
        done = threading.Event()

        def broken():
            raise RuntimeError('no OpenGL')

        worker = dust.Worker(lambda: None, create=broken, play=lambda kind: done.set())
        self.assertEqual(worker(), '')
        self.assertTrue(done.wait(2))

    def test_no_visible_or_saved_windows_is_silent(self):
        self.system.min.clear()
        self.desktop.toggle()
        self.assertEqual(self.sounds, [])
        self.assertEqual(self.overlay.runs, [])

    def test_busy_worker_does_not_schedule_or_play_again(self):
        entered, release, finished = threading.Event(), threading.Event(), threading.Event()

        class SlowDesktop:
            overlay = mock.Mock()
            def toggle(self):
                entered.set()
                release.wait(2)
                finished.set()

        worker = dust.Worker(mock.Mock(), create=SlowDesktop, play=mock.Mock())
        self.assertEqual(worker(), '')
        self.assertTrue(entered.wait(2))
        self.assertEqual(worker(), '')
        self.assertTrue(worker.snaps.empty())
        release.set()
        self.assertTrue(finished.wait(2))
        worker.play.assert_not_called()



if __name__ == '__main__':
    unittest.main()
