"""Generate two deterministic 20 Hz teaching signals, never hardware readings."""
import csv
import math
import random
from pathlib import Path


def generate(name, signal):
    rng = random.Random(42)
    path = Path(__file__).parent / 'data' / (name + '.csv')
    with path.open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['time_s', 'reference_m', 'measured_m'])
        for i in range(201):
            t = i / 20
            x = signal(t)
            writer.writerow([f'{t:.2f}', f'{x:.6f}', f'{x+rng.gauss(0, .08):.6f}'])


if __name__ == '__main__':
    generate('step', lambda t: 1 if t < 5 else 2)
    generate('wave', lambda t: 1.5 + .3 * math.sin(t * math.pi / 2))
