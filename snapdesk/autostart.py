"""Start listening at login."""
import os
import pathlib
import subprocess
import sys


def windows_entry():
    return pathlib.Path(os.environ['APPDATA'],
                        'Microsoft/Windows/Start Menu/Programs/Startup/snapdesk.cmd')


def systemd_unit():
    return pathlib.Path.home() / '.config/systemd/user/snapdesk.service'


def windows_script(python, options):
    pythonw = str(python).replace('python.exe', 'pythonw.exe')
    args = subprocess.list2cmdline(['-m', 'snapdesk', 'listen', *options])
    return f'@echo off\nstart "" "{pythonw}" {args}\n'


def unit_text(python, options):
    def quote(arg):
        arg = arg.replace('\\', '\\\\').replace('"', '\\"')
        return '"' + arg.replace('%', '%%').replace('$', '$$') + '"'
    command = ' '.join(quote(a) for a in [python, '-u', '-m', 'snapdesk', 'listen', *options])
    return ('[Unit]\nDescription=snapdesk finger snap listener\n'
            'PartOf=graphical-session.target\nAfter=graphical-session.target pipewire.service\n\n'
            f'[Service]\nExecStart={command}\nRestart=on-failure\nRestartSec=5\n\n'
            '[Install]\nWantedBy=graphical-session.target\n')


def install(options):
    if sys.platform == 'win32':
        path = windows_entry()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(windows_script(sys.executable, options))
    else:
        path = systemd_unit()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(unit_text(sys.executable, options))
        subprocess.run(['systemctl', '--user', 'daemon-reload'], check=True)
        subprocess.run(['systemctl', '--user', 'enable', '--now', 'snapdesk'], check=True)
    print(f'Installed: {path}')


def uninstall():
    if sys.platform == 'win32':
        windows_entry().unlink(missing_ok=True)
    else:
        subprocess.run(['systemctl', '--user', 'disable', '--now', 'snapdesk'])
        systemd_unit().unlink(missing_ok=True)
    print('Autostart removed.')
