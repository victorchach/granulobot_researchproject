"""Scratch: size and frequency of the magnet pair vibration (spec 008 follow-up)."""
import csv, sys
import numpy as np

def load(path):
    with open(path) as f:
        r = csv.reader(f); h = next(r); d = np.array([list(map(float, x)) for x in r])
    return {k: d[:, i] for i, k in enumerate(h)}

def report(label, path, t0=2.0, t1=4.0):
    c = load(path); t = c["t_s"]; m = (t > t0) & (t <= t1)
    rate = 1 / np.median(np.diff(t[m]))
    x = c["A_active_angle_rad"][m]; tt = t[m]
    x = x - np.polyval(np.polyfit(tt, x, 5), tt)
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / rate)
    hi = f > 5
    peak = f[hi][np.argmax(np.abs(F[hi]))]
    G = F.copy(); G[(f < 5)] = 0
    vib = np.fft.irfft(G, len(x))
    print(f"{label:24s} rate {rate:6.0f} Hz | rotor A lab vibration (>5 Hz): rms {vib.std()*1e3:.2f} mrad, "
          f"peak {np.abs(vib).max()*1e3:.2f} mrad at {peak:.1f} Hz | theta amp {np.ptp(c['A_active_rel_angle_rad'][m])/2:.3f} rad")

if __name__ == "__main__":
    for arg in sys.argv[1:]:
        label, path = arg.split("=")
        report(label, path)
