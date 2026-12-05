import statistics as st
import torsion_probe as tp
p = tp.p
W = p.M * p.gravity
bound = p.mu_ground * W * p.ground_friction_radius_factor * p.R
print("Spinning: excess N vs omega")
for dt in (1e-4, 5e-5, 2.5e-5):
    izz, out = tp.run(dt, 2 * bound, duration=0.1)
    late = [r for r in out if r[1] > 0.5]
    k = st.mean((r[3] - W) / r[1] for r in late)
    print(f"  dt={dt:.1e}: (N-W)/omega = {k*1e3:.3f} mN per rad/s, times dt = {k*dt*1e6:.3f} uN.s per rad/s")
print("Sliding in x with F = 2 mu W (spinning friction on):")
for dt in (1e-4, 5e-5, 2.5e-5):
    izz, out = tp.run(dt, 0.0, duration=0.1, force_x=2 * p.mu_ground * W)
    late = out[len(out)//2:]
    print(f"  dt={dt:.1e}: N mean {st.mean(r[3] for r in late):.4f} N, v_end {out[-1][8]:.4f} m/s (Coulomb {p.mu_ground*p.gravity*0.1:.4f})")
print("Sliding in x, spinning friction off:")
for dt in (1e-4, 2.5e-5):
    izz, out = tp.run(dt, 0.0, duration=0.1, force_x=2 * p.mu_ground * W, spin_factor=0.0)
    late = out[len(out)//2:]
    print(f"  dt={dt:.1e}: N mean {st.mean(r[3] for r in late):.4f} N, v_end {out[-1][8]:.4f} m/s")
