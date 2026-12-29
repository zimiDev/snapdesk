"""Find finger snaps in a stream of microphone blocks."""
import array
import collections
import math

from . import model

RATE = model.RATE
BLOCK = 128            # 8 ms

# Tuning
MIN_PEAK = 0.08        # quietest peak (0..1) that counts
RISE = 4.0             # high-pass onset must be this many times louder than the background
MIN_BRIGHT = 0.45      # share of energy above ~1.5 kHz (voice and thumps are low)
MAX_TAIL = 0.25        # loudness 60-120 ms later, relative to the onset (snaps die fast)
COOLDOWN = 2.5         # seconds; longer than the dust animation

WINDOW = 15            # blocks examined after an onset (120 ms)
THRESHOLD = 0.6        # trained model: how sure it must be that it is a snap


class HighPass:
    """Second-order Butterworth high-pass."""

    def __init__(self, cutoff=1500.0):
        w = 2 * math.pi * cutoff / RATE
        alpha = math.sin(w) / math.sqrt(2)
        c = math.cos(w)
        a0 = 1 + alpha
        self.b0 = self.b2 = (1 + c) / 2 / a0
        self.b1 = -(1 + c) / a0
        self.a1 = -2 * c / a0
        self.a2 = (1 - alpha) / a0
        self.x1 = self.x2 = self.y1 = self.y2 = 0.0

    def run(self, samples):
        out = []
        for x in samples:
            y = (self.b0 * x + self.b1 * self.x1 + self.b2 * self.x2
                 - self.a1 * self.y1 - self.a2 * self.y2)
            self.x2, self.x1 = self.x1, x
            self.y2, self.y1 = self.y1, y
            out.append(y)
        return out


class Detector:
    def __init__(self, log=None, trained=None, collect=False,
                 threshold=THRESHOLD, cooldown=COOLDOWN):
        self.threshold = threshold
        self.cooldown = cooldown
        self.trained = trained
        self.collect = collect   # calibration: report every onset
        self.sound = []          # samples of the last onset
        self.filter = HighPass()
        self.log = log or (lambda msg: None)
        self.floor = 0.005
        self.recent = collections.deque([0.0] * 3, maxlen=3)
        self.pending = None      # blocks collected since an onset
        self.time = 0.0
        self.quiet_until = 0.5   # ignore the stream starting up

    def feed(self, samples):
        """Take BLOCK floats in -1..1; return True when a snap is confirmed."""
        self.time += BLOCK / RATE
        high = self.filter.run(samples)
        energy = sum(x * x for x in samples)
        high_energy = sum(x * x for x in high)
        rms = math.sqrt(energy / BLOCK)
        peak = max(map(abs, samples))
        high_rms = math.sqrt(high_energy / BLOCK)
        block = (rms, energy, high_energy, peak, samples)

        if self.pending is None:
            sharp = (peak >= MIN_PEAK and high_rms > RISE * self.floor
                     and high_rms > 2.5 * max(self.recent))
            if sharp and self.time >= self.quiet_until:
                self.pending = [block]
            else:
                self.floor = max(0.001, 0.99 * self.floor + 0.01 * high_rms)
            self.recent.append(high_rms)
            return False

        self.pending.append(block)
        self.recent.append(high_rms)
        if len(self.pending) < WINDOW:
            return False

        blocks, self.pending = self.pending, None
        head = blocks[:4]
        loudest = max(b[0] for b in head)
        tail = sum(b[0] for b in blocks[8:]) / len(blocks[8:])
        bright = sum(b[2] for b in head) / (sum(b[1] for b in head) or 1.0)
        ratio = tail / loudest
        self.sound = [x for b in blocks for x in b[4]]
        if self.collect:
            self.quiet_until = self.time + 0.3
            return True
        if self.trained:
            sure = model.score(self.trained, model.features(self.sound))
            snap = sure >= self.threshold
        else:
            sure = -1.0
            snap = bright >= MIN_BRIGHT and ratio <= MAX_TAIL
        self.log(f"{'SNAP' if snap else 'no  '} peak={max(b[3] for b in head):.2f} "
                 f"bright={bright:.2f} tail={ratio:.2f} model={sure:.2f}")
        if snap:
            self.quiet_until = self.time + self.cooldown
        return snap


def floats(data):
    """16-bit native-endian PCM bytes to floats in -1..1."""
    return [x / 32768 for x in array.array('h', data)]


class Trigger:
    """Turns snaps into actions: one snap, or two in quick succession."""

    PAIR = 1.2       # the second snap must follow within this many seconds

    def __init__(self, double=False, **options):
        if double:
            options['cooldown'] = 0.2
        self.double = double
        self.detector = Detector(**options)
        self.first = None
        self.quiet_until = 0.0

    def feed(self, samples):
        if not self.detector.feed(samples):
            return False
        if not self.double:
            return True
        now = self.detector.time
        if now < self.quiet_until:
            return False
        if self.first is not None and now - self.first <= self.PAIR:
            self.first = None
            self.quiet_until = now + COOLDOWN
            return True
        self.first = now
        return False
