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
RETURN_SECONDS = 2.3   # the windows coming back; also under the cooldown
HIT = 1.45             # s; the windows are nearly whole again here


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


def synth_return():
    """Ash rushing back, rising tones, then a deep hit with a ringing chord."""
    rng = random.Random(3)
    low, out = 0.0, []
    for i in range(int(RATE * RETURN_SECONDS)):
        t = i / RATE
        rise = min(t / HIT, 1.0)
        after = max(t - HIT, 0.0)
        low += (0.04 + 0.56 * rise ** 2) * (rng.uniform(-1, 1) - low)
        swell = rise ** 2.2 * math.exp(-after * 14)
        grain = rng.uniform(-1, 1) if rng.random() < 0.003 * rise ** 2 * (t < HIT) else 0.0
        x = low * swell * 0.9 + grain * 0.25
        for k, freq in enumerate((293.7, 440.0, 587.3, 880.0)):    # gliding up an octave
            phase = 2 * math.pi * freq * (0.5 * t + 0.25 * min(t, HIT) ** 2 / HIT + 0.5 * after)
            x += math.sin(phase) * swell * (0.7 + 0.3 * math.sin(2 * math.pi * (7 + k) * t)) * 0.07
        if t >= HIT:
            attack = min(after / 0.008, 1.0)
            boom = math.sin(2 * math.pi * (42 * after + 3.5 * (1 - math.exp(-after * 10))))
            x += boom * math.exp(-after * 4) * 0.75 * attack
            for freq, level in ((587.3, 0.14), (740.0, 0.10), (880.0, 0.09), (1174.7, 0.07)):
                x += math.sin(2 * math.pi * freq * after) * math.exp(-after * 3.2) * level * attack
        out.append(x * min((RETURN_SECONDS - t) / 0.3, 1.0))
    scale = 22000 / max(map(abs, out))
    return array.array('h', [int(x * scale) for x in out])


def path(kind='snap'):
    """The user's own file if there is one, else the built-in sound.

    kind is 'snap' (custom.wav) or 'restore' (custom-return.wav).
    """
    back = kind == 'restore'
    custom = data_dir() / ('custom-return.wav' if back else 'custom.wav')
    if custom.exists():
        return custom
    built_in = data_dir() / ('return.wav' if back else 'snap.wav')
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
