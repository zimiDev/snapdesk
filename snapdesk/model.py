"""Tiny snap / not-snap classifier in pure Python (no numpy).

Only numeric features are ever saved, never audio.
"""
import cmath
import json
import math

from .paths import data_dir

RATE = 16000
SIZE = 512             # 32 ms analysed from the onset
EDGES = [200, 600, 1100, 1700, 2300, 2900, 3600, 4800, 6200, 8000]
DATA = data_dir() / 'samples.json'


def fft(x):
    n = len(x)
    if n == 1:
        return x
    even, odd = fft(x[0::2]), fft(x[1::2])
    turned = [cmath.exp(-2j * math.pi * k / n) * odd[k] for k in range(n // 2)]
    return ([e + t for e, t in zip(even, turned)]
            + [e - t for e, t in zip(even, turned)])


def features(samples):
    """Loudness-independent description of one sound, starting at its onset."""
    head = samples[:SIZE] + [0.0] * max(0, SIZE - len(samples))
    # fade out only: a symmetric window would erase the attack
    faded = [x if i < SIZE // 2 else
             x * 0.5 * (1 + math.cos(math.pi * (i - SIZE // 2) / (SIZE // 2)))
             for i, x in enumerate(head)]
    power = [abs(v) ** 2 for v in fft([complex(x) for x in faded])[1:SIZE // 2]]
    freqs = [k * RATE / SIZE for k in range(1, SIZE // 2)]
    total = sum(power) + 1e-12
    bands = [math.log10(sum(p for f, p in zip(freqs, power) if lo <= f < hi) / total + 1e-4)
             for lo, hi in zip(EDGES, EDGES[1:])]
    centroid = sum(f * p for f, p in zip(freqs, power)) / total / 1000
    flatness = math.exp(sum(math.log(p + 1e-12) for p in power) / len(power)) / (total / len(power))
    # how the sound dies away: 8 ms steps relative to the loudest one
    env = [math.sqrt(sum(x * x for x in samples[i:i + 128]) / 128)
           for i in range(0, 128 * 12, 128)]
    top = max(env) + 1e-9
    decay = [math.log10(e / top + 1e-3) for e in env]
    crest = max(map(abs, head)) / (math.sqrt(sum(x * x for x in head) / SIZE) + 1e-9)
    return bands + decay + [centroid, flatness, crest / 10]


def similarity(a, b):
    return math.exp(-sum((p - q) ** 2 for p, q in zip(a, b)) / len(a))


def scale(row, mean, std):
    return [(v - m) / s for v, m, s in zip(row, mean, std)]


def train(rows, labels, steps=300, penalty=0.01):
    """Class-balanced kernel logistic regression; label 1 = snap."""
    cols = list(zip(*rows))
    mean = [sum(c) / len(c) for c in cols]
    std = [math.sqrt(sum((v - m) ** 2 for v in c) / len(c)) or 1.0
           for c, m in zip(cols, mean)]
    known = [scale(r, mean, std) for r in rows]
    kernel = [[similarity(a, b) for b in known] for a in known]
    n, ones = len(labels), sum(labels)
    share = [0.5 / ones if label else 0.5 / (n - ones) for label in labels]
    weights, bias = [0.0] * n, 0.0
    for _ in range(steps):
        err = [(sigmoid(sum(w * k for w, k in zip(weights, line)) + bias) - label) * part
               for line, label, part in zip(kernel, labels, share)]
        weights = [w - 8 * (e + penalty * w / n) for w, e in zip(weights, err)]
        bias -= sum(err)
    return {'mean': mean, 'std': std, 'known': known, 'weights': weights, 'bias': bias}


def sigmoid(z):
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))


def score(model, row):
    """Probability that the sound is a snap."""
    q = scale(row, model['mean'], model['std'])
    return sigmoid(model['bias'] + sum(
        w * similarity(q, k) for w, k in zip(model['weights'], model['known'])))


def load(path=DATA):
    """Model trained from the saved samples, or None before calibration."""
    try:
        with open(path) as handle:
            samples = json.load(handle)
    except FileNotFoundError:
        return None
    rows = samples['snap'] + samples['clap'] + samples['noise']
    labels = [1] * len(samples['snap']) + [0] * (len(samples['clap']) + len(samples['noise']))
    return train(rows, labels)
