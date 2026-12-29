import sys
import unittest
from unittest import mock

from snapdesk import actions, audio, autostart
from snapdesk.__main__ import parse


class PlatformTest(unittest.TestCase):
    def test_default_action_per_system(self):
        with mock.patch.object(sys, 'platform', 'win32'):
            self.assertIs(actions.choose().fallback, actions.show_desktop_windows)
        with mock.patch.object(sys, 'platform', 'linux'):
            self.assertIs(actions.choose(), actions.toggle_gnome)

    def test_windows_presses_and_releases_win_d(self):
        ctypes = mock.MagicMock()
        with mock.patch.dict(sys.modules, {'ctypes': ctypes}):
            actions.show_desktop_windows()
        calls = [(c.args[0], c.args[2]) for c in ctypes.windll.user32.keybd_event.call_args_list]
        self.assertEqual(calls, [(0x5B, 0), (0x44, 0), (0x44, 2), (0x5B, 2)])

    def test_sounddevice_blocks_are_bytes(self):
        module = mock.MagicMock()
        stream = module.RawInputStream.return_value.__enter__.return_value
        stream.read.return_value = (bytearray(256), False)
        with mock.patch.dict(sys.modules, {'sounddevice': module}), \
                mock.patch.object(audio.shutil, 'which', return_value=None):
            source = audio.blocks()
            self.assertEqual(next(source), bytes(256))
            source.close()

    def test_autostart_files(self):
        script = autostart.windows_script(r'C:\Py Dir\python.exe', ['--double'])
        self.assertIn(r'"C:\Py Dir\pythonw.exe" -m snapdesk listen --double', script)
        unit = autostart.unit_text('/usr/bin/python3', ['--command', 'echo "$HOME" 5%'])
        self.assertIn(r'"echo \"$$HOME\" 5%%"', unit)

    def test_options_parse(self):
        args = parse(['listen', '--double', '--threshold', '0.7'])
        self.assertTrue(args.double)
        self.assertEqual(args.threshold, 0.7)


if __name__ == '__main__':
    unittest.main()
