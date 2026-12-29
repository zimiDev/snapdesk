"""Microphone as an iterator of 16-bit mono blocks. Nothing is written to disk."""
import shutil
import subprocess

from .detector import BLOCK, RATE


def blocks():
    if shutil.which('pw-record'):
        yield from _pipewire()
    else:
        yield from _sounddevice()


def _pipewire():
    recorder = subprocess.Popen(
        ['pw-record', '--raw', '--rate', str(RATE), '--channels', '1',
         '--format', 's16', '--latency', '32ms', '-'], stdout=subprocess.PIPE)
    try:
        while True:
            data = recorder.stdout.read(BLOCK * 2)
            if len(data) < BLOCK * 2:
                raise SystemExit('microphone stopped')
            yield data
    finally:
        recorder.terminate()


def _sounddevice():
    try:
        import sounddevice
    except (ImportError, OSError):
        raise SystemExit('Audio support missing: pip install sounddevice')
    with sounddevice.RawInputStream(samplerate=RATE, blocksize=BLOCK,
                                    channels=1, dtype='int16') as stream:
        while True:
            data, _overflowed = stream.read(BLOCK)
            yield bytes(data)
