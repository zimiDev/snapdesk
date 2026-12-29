"""The sound after a snap: synthesised here, switched with `snapdesk sound`."""
import array
import math
import random
import shutil
import subprocess
import sys
import wave

from .paths import data_dir

RATE = 22050
SECONDS = 0.9          # shorter than the cooldown, so it cannot trigger itself


def switch_file():
    return data_dir() / 'sound-off'


def enabled():
    return not switch_file().exists()


def set_enabled(on):
    data_dir().mkdir(parents=True, exist_ok=True)
    if on:
        switch_file().unlink(missing_ok=True)
    else:
        switch_file().touch()


def synth():
    """A soft whoosh of blowing dust, darkening as it fades, as 16-bit samples."""
    rng = random.Random(7)
    total = int(RATE * SECONDS)
    low, out = 0.0, []
    for i in range(total):
        t = i / total
        low += (0.5 - 0.44 * t) * (rng.uniform(-1, 1) - low)
        envelope = min(1.0, t / 0.08) * (1 - t) ** 2
        grain = rng.uniform(-1, 1) if rng.random() < 0.004 * (1 - t) else 0.0
        out.append(max(-1.0, min(1.0, (low * 0.9 + grain * 0.5) * envelope)))
    return array.array('h', [int(x * 22000) for x in out])


def path():
    """custom.wav if the user put one there, else the built-in sound."""
    custom = data_dir() / 'custom.wav'
    if custom.exists():
        return custom
    built_in = data_dir() / 'snap.wav'
    if not built_in.exists():
        data_dir().mkdir(parents=True, exist_ok=True)
        samples = synth()
        if sys.byteorder == 'big':
            samples.byteswap()
        with wave.open(str(built_in), 'wb') as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(RATE)
            out.writeframes(samples.tobytes())
    return built_in


def play():
    """Start the sound without waiting for it; silent if switched off."""
    if not enabled():
        return
    file = str(path())
    if sys.platform == 'win32':
        import winsound
        winsound.PlaySound(file, winsound.SND_FILENAME | winsound.SND_ASYNC)
        return
    player = shutil.which('pw-play') or shutil.which('paplay')
    if player:
        subprocess.Popen([player, file])
