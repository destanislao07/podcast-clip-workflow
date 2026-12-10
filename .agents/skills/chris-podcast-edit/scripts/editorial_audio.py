"""Make 48 kHz PCM stems for a dialogue-led documentary edit (Python standard library)."""
import argparse
import math
import random
import sys
import wave
from array import array
from functools import lru_cache
from pathlib import Path

RATE = 48_000
TAU = math.tau
# Low string voicings and sparse piano responses share a tonal center.
# Phrase lengths are musical time, independent of any episode's edit points.
PHRASES = (
    (8.4, (38, 53, 57), (50, 57, 64)),
    (7.7, (34, 53, 57), (46, 53, 57)),
    (8.9, (43, 50, 55), (55, 58, 50)),
    (7.5, (45, 52, 57), (52, 57, 60)),
    (8.6, (38, 53, 57), (50, 60, 62)),
    (7.9, (36, 52, 55), (55, 52, 60)),
)
BOW_TAIL = 1.1


def pitch(note):
    return 440 * 2 ** ((note - 69) / 12)


@lru_cache(maxsize=12)
def bow_table(note):
    """A low string with a broad wooden-body resonance and softened upper modes."""
    weights = []
    for mode in range(1, 13):
        hz = mode * pitch(note)
        body = .42 + .59 * math.exp(-((hz - 178) / 95) ** 2) + .70 * math.exp(-((hz - 425) / 155) ** 2)
        weights.append(body * math.exp(-hz / 1080) / mode ** 1.05)
    size = 4096
    return [sum(weight * math.sin(TAU * i * h / size + .15 * h * h)
                for h, weight in enumerate(weights, start=1)) for i in range(size)]


def bow_into(track, note, start, bow_length, level, player):
    first = round(start * RATE)
    count = min(round(bow_length * RATE), len(track) - first)
    table = bow_table(note)
    hz = pitch(note)
    phase = player * .17
    for i in range(count):
        t = i / RATE
        swell = min(1, t / .95, max(0, (bow_length - t) / BOW_TAIL))
        sway = math.sin(TAU * (4.4 + .22 * player) * t + player)
        # Gentle vibrato and gradual changes in bow pressure.
        phase += (hz / RATE) * (1 + .0016 * sway)
        wave_value = table[int(phase * len(table)) % len(table)]
        pressure = .94 + .06 * math.sin(TAU * .23 * t + player)
        track[first + i] += level * pressure * swell * swell * wave_value


@lru_cache(maxsize=16)
def felt_key(note):
    """Felted hammer, stretched decaying partials and a lightly detuned unison."""
    hz = pitch(note)
    modes = [(1.0, .72, .77), (1.00061, .38, .72), (2.0003, .43, 1.10),
             (3.0008, .17, 1.68), (4.0019, .084, 2.3), (5.0036, .036, 3.0)]
    length = round(4.15 * RATE)
    key = array('f', [0]) * length
    for ratio, gain, decay in modes:
        step = TAU * hz * ratio / RATE
        damp = math.exp(-decay / RATE)
        # A damped sinusoidal recurrence keeps synthesis dependency-free.
        a, b = 2 * damp * math.cos(step), damp * damp
        y0, y1 = 0.0, gain * math.sin(step)
        for i in range(length):
            key[i] += y0
            y0, y1 = y1, a * y1 - b * y0
    for i in range(length):
        attack = 1 - math.exp(-i / (RATE * .009))
        release = min(1.0, (length - 1 - i) / (RATE * .42))
        key[i] *= attack * attack * release * release
    return key


def encode(samples):
    pcm = array('h', (round(max(-1.0, min(1.0, value)) * 32767) for value in samples))
    if sys.byteorder == 'big':
        pcm.byteswap()
    return pcm.tobytes()


def write_bed(path, total):
    rng = random.Random(43019)
    tail = array('f')
    start = 0
    phrase = 0
    with wave.open(str(path), 'wb') as out:
        out.setparams((1, 2, RATE, total, 'NONE', 'not compressed'))
        while start < total:
            seconds, strings, piano = PHRASES[phrase % len(PHRASES)]
            span = min(round(seconds * RATE), total - start)
            size = min(span + round(BOW_TAIL * RATE), total - start)
            block = array('f', [0]) * size
            block[:len(tail)] = tail
            for player, (note, level, delay) in enumerate(zip(strings, (.075, .053, .032), (0, .21, .54))):
                bow_into(block, note, delay, seconds + BOW_TAIL - delay, level, player)
            key_events = zip(piano, (.02, .22, .59), (.11, .073, .061))
            for position, (note, fraction, level) in enumerate(key_events):
                onset = round((fraction * seconds + rng.uniform(-.07, .07)) * RATE)
                if phrase == 0 and position == 0:
                    onset = min(onset, total // 20)
                if onset >= size:
                    continue
                key = felt_key(note)
                for i in range(min(len(key), size - onset)):
                    block[onset + i] += level * key[i]
            attack = min(.48 * RATE, total * .16)
            release = min(1.5 * RATE, total * .36)
            out.writeframesraw(encode(block[i] * min(1, (start + i) / attack, (total - 1 - start - i) / release)
                                      for i in range(span)))
            tail = block[span:]
            start += span
            phrase += 1


def write_cue(path, seconds, kind):
    rng = random.Random(43)
    samples = array('f')
    slow = mid = edge = 0.0
    length = round(seconds * RATE)
    for i in range(length):
        t = i / RATE
        x = i / (length - 1)
        noise = rng.uniform(-1, 1)
        slow += .032 * (noise - slow)
        mid += .12 * (noise - mid)
        edge += .38 * (noise - edge)
        if kind == 'paper':
            # Friction rises before the sheet settles.
            swell = math.sin(math.pi * x) ** 1.4
            rustle = .55 + .45 * math.exp(-((x - .68) / .16) ** 2)
            value = swell * rustle * (slow + .28 * (mid - slow) + .10 * (edge - mid))
        else:
            body = sum(gain * math.cos(TAU * hz * t) * math.exp(-decay * t)
                       for hz, gain, decay in ((164, .59, 39), (256, .31, 68), (413, .19, 96)))
            value = (1 - math.exp(-t / .0032)) ** 2 * (body + mid * math.exp(-71 * t))
        samples.append(value * min(1.0, (length - 1 - i) / (RATE * .012)))
    peak = max(abs(v) for v in samples)
    with wave.open(str(path), 'wb') as out:
        out.setparams((1, 2, RATE, length, 'NONE', 'not compressed'))
        out.writeframes(encode(.28 * v / peak for v in samples))
    peak_frame = max(range(length), key=lambda i: abs(samples[i]))
    print(f'{path.name} peak at {1000 * peak_frame / RATE:.1f} ms from cue start')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--seconds', type=float, help='Duration of the generated music bed.')
    parser.add_argument('--cues-only', action='store_true',
                        help='Generate the transition sounds for use with an existing music track.')
    args = parser.parse_args()
    if args.seconds is not None and (not math.isfinite(args.seconds) or args.seconds < .1):
        parser.error('Provide a duration of at least 0.1 seconds.')
    if args.seconds is None and not args.cues_only:
        parser.error('Supply --seconds for a composed bed, or --cues-only for transition sounds.')
    args.output.mkdir(parents=True, exist_ok=True)
    if not args.cues_only:
        write_bed(args.output / 'market-bed.wav', round(RATE * args.seconds))
    write_cue(args.output / 'paper-reveal.wav', .24, 'paper')
    write_cue(args.output / 'data-tick.wav', .14, 'desk')


if __name__ == '__main__':
    main()
