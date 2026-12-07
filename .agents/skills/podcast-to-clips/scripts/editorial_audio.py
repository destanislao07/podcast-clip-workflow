"""Generate original 48 kHz PCM stems for a Remotion edit."""
import argparse
import math
import random
import struct
import wave
from pathlib import Path

RATE = 48000
BEAT = 60 / 112
CHORDS = [(50, 66, 69), (55, 71, 74), (52, 67, 71), (57, 69, 73)]


def tone(note, time):
    hz = 440 * 2 ** ((note - 69) / 12)
    return math.sin(math.tau * hz * time)


def bed(time):
    bar = int(time / (4 * BEAT))
    position = time % (4 * BEAT)
    notes = CHORDS[bar % len(CHORDS)]
    beat = position % BEAT
    half = position % (BEAT / 2)
    step = int(position / (BEAT / 2))
    bass = tone(notes[0] - 12, beat) * math.exp(-9 * beat)
    mallet = tone(notes[1 + (step // 2) % 2], half) * math.exp(-16 * half)
    shaker = math.sin(4800 * half + 3 * math.sin(7310 * half)) * math.exp(-120 * half)
    attack = min(1, half / 0.007)
    accent = 1 if step in (1, 4, 7) else 0.24
    return attack * (0.11 * bass + 0.14 * accent * mallet + 0.018 * shaker)


def write_stem(path, duration, sample):
    count = round(RATE * duration)
    with wave.open(str(path), 'wb') as out:
        out.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        for first in range(0, count, RATE):
            block = bytearray()
            for i in range(first, min(first + RATE, count)):
                fade = min(1, i / 480, (count - 1 - i) / 960)
                block.extend(struct.pack('<h', round(32767 * fade * sample(i / RATE))))
            out.writeframes(block)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--seconds', type=float, required=True)
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds < 0.1:
        parser.error('Provide a duration of at least 0.1 seconds.')
    args.output.mkdir(parents=True, exist_ok=True)
    noise = random.Random(27)
    previous = 0.0

    def paper(time):
        nonlocal previous
        previous = 0.78 * previous + 0.22 * noise.uniform(-1, 1)
        return 0.38 * previous * math.sin(math.pi * time / 0.24) ** 2

    def data_tick(time):
        return 0.2 * (tone(79, time) + 0.3 * tone(86, time)) * math.exp(-42 * time)

    write_stem(args.output / 'market-bed.wav', args.seconds, bed)
    write_stem(args.output / 'paper-reveal.wav', 0.24, paper)
    write_stem(args.output / 'data-tick.wav', 0.14, data_tick)


if __name__ == '__main__':
    main()
