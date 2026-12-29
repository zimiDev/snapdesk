"""Guided recording of your snaps, claps and background noise."""
import json
import random
import time

from . import audio, model
from .detector import THRESHOLD, Detector, floats

LABELS = ('snap', 'clap', 'noise')
ROUNDS = [  # label, text key, sounds wanted (None = timed), seconds
    ('snap', 'quiet', 25, 90),
    ('snap', 'music', 15, 60),
    ('clap', 'clap', 25, 90),
    ('noise', 'noise', None, 60),
]
TEXT = {
    'en': {
        'quiet': 'SNAP your fingers, one second apart, near and far.',
        'music': 'Play some music or a video and SNAP over it.',
        'clap': 'CLAP, with flat and with cupped hands.',
        'noise': 'NO snapping: talk, type, knock on the desk.',
        'ready': 'Press Enter when ready...', 'heard': 'heard',
        'few': 'Too few samples (need 10 snaps and 10 claps). Nothing saved.',
        'check': 'Correct answers on sounds the model had not heard:',
    },
    'uz': {
        'quiet': 'SNAP qiling, har safar 1 soniya kutib. Yaqindan ham, uzoqdan ham.',
        'music': "Endi musiqa yoki video qo'yib, shovqin ustida SNAP qiling.",
        'clap': 'QARSAK chaling: kaftni yassi ham, chuqur ham qilib.',
        'noise': 'SNAPSIZ oddiy shovqin: gapiring, yozing, stolni taqillating.',
        'ready': "Tayyor bo'lsangiz Enter bosing...", 'heard': 'eshitildi',
        'few': "Namuna kam (kamida 10 snap va 10 qarsak). Hech narsa saqlanmadi.",
        'check': "Model eshitmagan tovushlarda to'g'ri javoblar:",
    },
}


def record(seconds, wanted, heard):
    detector = Detector(collect=True)
    found, end = [], time.monotonic() + seconds
    stream = audio.blocks()
    try:
        for data in stream:
            if detector.feed(floats(data)):
                found.append(model.features(detector.sound))
                print(f'\r  {heard}: {len(found)}' + (f'/{wanted}' if wanted else ''),
                      end='', flush=True)
            if time.monotonic() >= end or (wanted and len(found) >= wanted):
                break
    finally:
        stream.close()
    print()
    return found


def accuracy(samples, threshold=THRESHOLD, folds=8):
    """Cross-validation: judge each sound with a model that never heard it."""
    items = [(row, label) for label, rows in samples.items() for row in rows]
    random.Random(0).shuffle(items)
    right = {label: [0, 0] for label in LABELS}
    for fold in range(folds):
        rest = [it for i, it in enumerate(items) if i % folds != fold]
        fitted = model.train([r for r, _ in rest], [int(l == 'snap') for _, l in rest])
        for row, label in items[fold::folds]:
            right[label][0] += (model.score(fitted, row) >= threshold) == (label == 'snap')
            right[label][1] += 1
    return right


def run(lang='en', add=False, threshold=THRESHOLD):
    text = TEXT[lang]
    samples = {label: [] for label in LABELS}
    if add and model.DATA.exists():
        samples.update(json.loads(model.DATA.read_text()))
    for label, key, wanted, seconds in ROUNDS:
        input(f"\n{text[key]}\n  {text['ready']}")
        samples[label] += record(seconds, wanted, text['heard'])
    if min(len(samples['snap']), len(samples['clap'])) < 10:
        raise SystemExit(text['few'])
    model.DATA.parent.mkdir(parents=True, exist_ok=True)
    model.DATA.write_text(json.dumps(samples))
    print('\n' + text['check'])
    for label, (good, total) in accuracy(samples, threshold).items():
        if total:
            print(f'  {label:6} {good}/{total}')
