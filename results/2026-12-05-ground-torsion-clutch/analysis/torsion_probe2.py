import statistics as st
import torsion_probe as tp
p = tp.p
W = p.M * p.gravity
bound = p.mu_ground * W * p.ground_friction_radius_factor * p.R
print(f"weight {W:.4f} N, bound {bound*1e3:.3f} mN.m")
for dt in (1e-4, 5e-5, 2.5e-5):
    for f in (0.5, 2.0):
        izz, out = tp.run(dt, f * bound, duration=0.1)
        late = out[len(out)//2:]
        fz = [r[3] for r in late]; tz = [r[4] for r in late]; n = [r[5] for r in late]; gap = [r[6] for r in late]
        print(f"dt={dt:.1e} T={f}b  contacts/step {st.mean(n):.2f}  Fz mean {st.mean(fz):.4f} N (min {min(fz):.3f} max {max(fz):.3f})"
              f"  Tz mean {st.mean(tz)*1e3:.3f} mN.m  gap {st.mean(gap)*1e6:.2f} um  |T_tilt| {st.mean(r[7] for r in late)*1e3:.3f}", flush=True)
