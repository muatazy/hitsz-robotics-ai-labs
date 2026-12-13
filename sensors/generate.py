"""Generate two deterministic 20 Hz teaching signals, never hardware readings."""
import argparse
import csv
import io
import math
import random
from pathlib import Path


def generate(name, signal, check=False):
    rng = random.Random(42)
    path = Path(__file__).parent / 'data' / (name + '.csv')
    with io.StringIO(newline="") as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['time_s', 'reference_m', 'measured_m'])
        for i in range(201):
            t = i / 20
            x = signal(t)
            writer.writerow([f'{t:.2f}', f'{x:.6f}', f'{x+rng.gauss(0, .08):.6f}'])
        data = stream.getvalue()
    if check:
        if path.read_text(encoding='ascii') != data:
            raise SystemExit(f'Fixture differs from seed 42: {path.name}')
    else:
        path.write_text(data, encoding='ascii', newline='')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare without writing')
    args = parser.parse_args()
    generate('step', lambda t: 1 if t < 5 else 2, args.check)
    generate('wave', lambda t: 1.5 + .3 * math.sin(t * math.pi / 2), args.check)
