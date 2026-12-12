"""Analyze a simulated distance sensor. All distances are in metres."""
import argparse
import csv
import math
from collections import deque
from pathlib import Path


def read_samples(path):
    with Path(path).open(newline='') as source:
        rows = csv.reader(source)
        if next(rows, None) != ['time_s', 'reference_m', 'measured_m']:
            raise ValueError('Expected time_s,reference_m,measured_m')
        samples = []
        for line, row in enumerate(rows, start=2):
            if len(row) != 3:
                raise ValueError(f'Expected three fields at line {line}')
            t, ref, obs = map(float, row)
            if not all(map(math.isfinite, (t, ref, obs))) or (samples and t <= samples[-1][0]):
                raise ValueError(f'Invalid value or time order at line {line}')
            samples.append((t, ref, obs))
    if not samples:
        raise ValueError('Empty signal')
    return tuple(zip(*samples))


def smooth(values, window):
    """One causal pass. Warm up with the number of observations seen so far."""
    if type(window) is not int or window < 1:
        raise ValueError('Window must be a positive integer')
    buffer = deque()
    total = 0.0
    for value in values:
        buffer.append(value)
        total += value
        if len(buffer) > window:
            total -= buffer.popleft()
        yield total / len(buffer)


def rmse(reference, values):
    if len(reference) == 0 or len(reference) != len(values):
        raise ValueError('Expected nonempty signals with matching lengths')
    return math.sqrt(math.fsum((a-b)**2 for a, b in zip(reference, values)) / len(values))


def step_delay(times, reference, values):
    """Detect a single upward step and the first post-step midpoint crossing."""
    changes = [i for i in range(1, len(times)) if reference[i] != reference[i-1]]
    if len(changes) != 1 or reference[0] >= reference[-1]:
        return None
    i = changes[0]
    threshold = (reference[0] + reference[-1]) / 2
    return next((times[j]-times[i] for j in range(i, len(times)) if values[j] >= threshold), None)


def run(path, window, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    times, ref, raw = read_samples(path)
    filtered = list(smooth(raw, window))
    a, b = rmse(ref, raw), rmse(ref, filtered)
    lag = step_delay(times, ref, filtered)
    print(f'{len(times)} simulated samples | raw RMSE {a:.6f} m | filtered RMSE {b:.6f} m')
    if lag is not None:
        print(f'Filtered step delay {lag:.3f} s')
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'filtered.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['time_s', 'reference_m', 'measured_m', 'smoothed_m'])
        writer.writerows(zip(times, ref, raw, filtered))
    with plt.style.context('dark_background'):
        fig, ax = plt.subplots(figsize=(10, 4.6), layout='constrained')
        fig.set_facecolor('#101b23')
        ax.set_facecolor('#101b23')
        ax.plot(times, raw, color='#87a3be', alpha=.8, lw=1, label='Raw')
        ax.plot(times, ref, color='#fed291', ls='--', label='Reference')
        ax.plot(times, filtered, color='#7af5d4', lw=2, label=f'Trailing mean · {window} samples')
        ax.set(xlabel='Time (s)', ylabel='Distance (m)')
        ax.set_title(f'Simulated range   /   RMSE   {a:.4f} m   →   {b:.4f} m', loc='left', pad=18)
        ax.legend(loc='lower center', bbox_to_anchor=(.5, 1.17), ncols=3, frameon=False)
        ax.grid(alpha=.13)
        ax.spines[['right','top']].set_visible(False)
        fig.savefig(out / 'signal.png', dpi=125)
        plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--window', type=int, default=5)
    parser.add_argument('--out', type=Path, default=Path('out'))
    args = parser.parse_args()
    run(args.csv, args.window, args.out)
