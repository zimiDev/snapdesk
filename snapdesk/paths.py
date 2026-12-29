import os
import pathlib
import sys


def data_dir():
    """Where samples and logs live: %APPDATA% on Windows, XDG elsewhere."""
    if sys.platform == 'win32':
        base = os.environ.get('APPDATA') or pathlib.Path.home() / 'AppData/Roaming'
    else:
        base = os.environ.get('XDG_DATA_HOME') or pathlib.Path.home() / '.local/share'
    return pathlib.Path(base) / 'snapdesk'
