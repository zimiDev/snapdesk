import os
import tempfile
import unittest
import wave
from unittest import mock

from snapdesk import sound
from snapdesk.__main__ import perform, snapsound


class SoundTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        env = mock.patch.dict(os.environ, {'APPDATA': temp.name, 'XDG_DATA_HOME': temp.name})
        env.start()
        self.addCleanup(env.stop)

    def test_switch_is_remembered(self):
        self.assertTrue(sound.enabled())
        sound.set_enabled(False)
        self.assertFalse(sound.enabled())
        sound.set_enabled(True)
        self.assertTrue(sound.enabled())

    def test_built_in_sound_is_shorter_than_two_seconds(self):
        with wave.open(str(sound.path())) as file:
            self.assertLess(file.getnframes() / file.getframerate(), 2)

    def test_return_sound_ends_within_the_cooldown(self):
        with wave.open(str(sound.path('restore'))) as file:
            self.assertAlmostEqual(file.getnframes() / file.getframerate(),
                                   sound.RETURN_SECONDS, places=2)
        self.assertLess(sound.RETURN_SECONDS, 2.5)

    def test_built_in_audio_is_deterministic_and_has_soft_endpoints(self):
        for synth, duration in ((sound.synth, sound.SECONDS),
                                (sound.synth_return, sound.RETURN_SECONDS)):
            samples = synth()
            self.assertEqual(samples, synth())
            self.assertEqual(len(samples), int(sound.RATE * duration))
            self.assertEqual(samples[0], 0)
            self.assertLess(abs(samples[-1]), 100)
            self.assertLessEqual(max(map(abs, samples)), 20000)
            self.assertGreater(max(map(abs, samples)), 10000)

    def test_upgrade_preserves_old_and_custom_sounds(self):
        old = sound.data_dir() / 'snap.wav'
        old.parent.mkdir(parents=True, exist_ok=True)
        old.write_bytes(b'legacy')
        fresh = sound.path()
        self.assertNotEqual(fresh, old)
        self.assertEqual(old.read_bytes(), b'legacy')
        own = fresh.with_name('custom.wav')
        own.write_bytes(b'custom')
        self.assertEqual(sound.path(), own)

    def test_own_return_sound_wins(self):
        own = sound.path('restore').with_name('custom-return.wav')
        own.touch()
        self.assertEqual(sound.path('restore'), own)
        self.assertNotEqual(sound.path(), own)

    def test_sound_follows_what_the_action_did(self):
        for done, expected in (('snap', 'snap'), ('restore', 'restore'), (None, 'snap')):
            with mock.patch.object(sound, 'play') as play:
                perform(lambda: done)
            play.assert_called_once_with(expected)
        with mock.patch.object(sound, 'play') as play:
            perform(lambda: '')
        play.assert_not_called()

    def test_action_failure_is_silent(self):
        with mock.patch.object(sound, 'play') as play, mock.patch('builtins.print'):
            perform(mock.Mock(side_effect=RuntimeError('failed')))
        play.assert_not_called()

    def test_switched_off_plays_nothing(self):
        sound.set_enabled(False)
        with mock.patch.object(sound, 'path') as path:
            sound.play()
        path.assert_not_called()

    def test_snapsound_command(self):
        with mock.patch('builtins.print'):
            snapsound(['off'])
            self.assertFalse(sound.enabled())
            snapsound([])
            self.assertTrue(sound.enabled())


if __name__ == '__main__':
    unittest.main()
