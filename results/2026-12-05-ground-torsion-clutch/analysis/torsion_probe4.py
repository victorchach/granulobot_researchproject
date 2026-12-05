import statistics as st
import torsion_probe as tp
p = tp.p
W = p.M * p.gravity
bound = p.mu_ground * W * p.ground_friction_radius_factor * p.R
izz = p.body_inertia_factor * p.M * p.R**2 + 1e-6
print(f"bound {bound*1e3:.3f} mN.m")
for dt in (1e-4, 5e-5, 2.5e-5):
    line = [f"dt={dt:.1e}"]
    for f in (0.5, 0.99, 2.0):
        _, out = tp.run(dt, f * bound, duration=0.1, spin_factor=0.0, clutch=True)
        t, w = out[-1][0], out[-1][1]
        line.append(f"T={f}b w={w:.5f} (C {max(0,(f-1)*bound)/izz*t:.5f}) N {st.mean(r[3] for r in out[len(out)//2:]):.4f}")
    _, out = tp.run(dt, 0.0, omega0=5.0, duration=0.4, spin_factor=0.0, clutch=True)
    tstop = next((t for t, w, *_ in out if w <= 1e-3), None)
    line.append(f"stop {tstop:.4f} s (C {izz*5/bound:.4f}) w_end {out[-1][1]:.1e}")
    print(" | ".join(line), flush=True)
