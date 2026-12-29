import os
import tempfile
import unittest
import wave
from unittest import mock

from snapdesk import sound
from snapdesk.__main__ import snapsound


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
