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
# Original non-musical effects, aligned to the first window's animation.
SECONDS = 1.6
RETURN_SECONDS = 1.9
HIT = 1.45
SOUND_REVISION = 2  # regenerate built-ins after an upgrade, keep custom WAVs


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


def _dust(restore):
    """Layered filtered noise: airborne grit, low air pressure and a soft tail."""
    rng = random.Random(3 if restore else 7)
    duration = RETURN_SECONDS if restore else SECONDS
    fast = slow = bass = 0.0
    out = []
    for i in range(int(RATE * duration)):
        t = i / RATE
        white = rng.uniform(-1, 1)
        fast += 0.27 * (white - fast)
        slow += 0.045 * (white - slow)
        bass += 0.008 * (white - bass)
        grit = fast - slow
        air = slow - bass
        if restore:
            swell = min(t / HIT, 1.0) ** 1.7 * math.exp(-max(0, t - HIT) * 8)
            impact = math.exp(-((t - HIT) / 0.12) ** 2)
            x = swell * (grit * 0.65 + air * 1.4) + impact * bass * 2.6
        else:
            bloom = min(t / 0.17, 1.0) * math.exp(-t * 2.5)
            x = bloom * (grit * (1.0 - 0.55 * t / duration) + air * 1.7 + bass * 0.7)
        # Soft endpoints, no sharp impulse or recognizable musical motif.
        fade = min(t / 0.025, (duration - t) / 0.10, 1.0)
        out.append(x * fade)
    scale = 20000 / max(map(abs, out))
    return array.array('h', [int(x * scale) for x in out])


def synth():
    """A soft, textured dispersal whoosh."""
    return _dust(False)


def synth_return():
    """A rising rush of dust and a soft settling low-frequency hit."""
    return _dust(True)


def path(kind='snap'):
    """The user's own file if there is one, else the built-in sound.

    kind is 'snap' (custom.wav) or 'restore' (custom-return.wav).
    """
    back = kind == 'restore'
    custom = data_dir() / ('custom-return.wav' if back else 'custom.wav')
    if custom.exists():
        return custom
    built_in = data_dir() / (f'return-v{SOUND_REVISION}.wav' if back else f'snap-v{SOUND_REVISION}.wav')
    if not built_in.exists():
        data_dir().mkdir(parents=True, exist_ok=True)
        samples = synth_return() if back else synth()
        if sys.byteorder == 'big':
            samples.byteswap()
        with wave.open(str(built_in), 'wb') as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(RATE)
            out.writeframes(samples.tobytes())
    return built_in


def play(kind='snap'):
    """Start the sound without waiting for it; silent if switched off."""
    if not enabled():
        return
    file = str(path(kind))
    if sys.platform == 'win32':
        import winsound
        winsound.PlaySound(file, winsound.SND_FILENAME | winsound.SND_ASYNC)
        return
    player = shutil.which('pw-play') or shutil.which('paplay')
    if player:
        subprocess.Popen([player, file])
