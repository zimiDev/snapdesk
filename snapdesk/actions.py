"""What a snap does."""
import subprocess
import sys

VK_LWIN, VK_D, KEYUP = 0x5B, 0x44, 0x0002


def show_desktop_windows():
    """Press Win+D: minimises everything, pressed again restores it."""
    import ctypes
    press = ctypes.windll.user32.keybd_event
    for key, flags in ((VK_LWIN, 0), (VK_D, 0), (VK_D, KEYUP), (VK_LWIN, KEYUP)):
        press(key, 0, flags, 0)


def toggle_gnome():
    """Return 'snap', 'restore', or '' when there was nothing to do."""
    result = subprocess.run(
        ['gdbus', 'call', '--session', '--dest', 'org.gnome.Shell',
         '--object-path', '/io/github/snapdesk',
         '--method', 'io.github.snapdesk.SnapDesk.Toggle'],
        capture_output=True, text=True, timeout=5)
    if result.returncode:
        raise RuntimeError('GNOME extension not reachable: ' + result.stderr.strip())
    # an extension from before this answer existed replies "()"
    replies = {"('restore',)": 'restore', "('',)": ''}
    return replies.get(result.stdout.strip(), 'snap')


def choose(command=None):
    """Return a function performing the action."""
    if command:
        return lambda: subprocess.Popen(command, shell=True)
    if sys.platform == 'win32':
        from .dust import Worker
        return Worker(fallback=show_desktop_windows)
    if sys.platform.startswith('linux'):
        return toggle_gnome
    raise SystemExit('No default action on this system; use --command "..."')
