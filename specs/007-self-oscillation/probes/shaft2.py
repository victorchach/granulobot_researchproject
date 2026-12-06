import sys, math
sys.path.insert(0, '/Users/vchacher/Documents/GitHub/granulobot_researchproject/src')
from granulobot.chrono_env import chrono, omega
def run(solver, shaft_I, iters=1000, dt=1e-4, beta=379.0, Jm=1e-7, fixed=True):
    s = chrono.ChSystemNSC()
    s.SetGravitationalAcceleration(chrono.ChVector3d(0,0,0))
    shell = chrono.ChBody(); shell.SetMass(0.044); shell.SetInertiaXX(chrono.ChVector3d(1e-4,1e-4,3.5e-5)); shell.SetFixed(fixed); s.AddBody(shell)
    rotor = chrono.ChBody(); rotor.SetMass(0.036); rotor.SetInertiaXX(chrono.ChVector3d(1e-5,1e-5,1.44e-5)); s.AddBody(rotor)
    rev = chrono.ChLinkMotorRotationTorque(); rev.Initialize(rotor, shell, chrono.ChFramed(chrono.ChVector3d(0,0,0)))
    f = chrono.ChFunctionConst(0.01); rev.SetTorqueFunction(f); s.AddLink(rev)
    sh_shell = chrono.ChShaft(); sh_shell.SetInertia(shaft_I); s.Add(sh_shell)
    sh_rotor = chrono.ChShaft(); sh_rotor.SetInertia(shaft_I); s.Add(sh_rotor)
    arm = chrono.ChShaft(); arm.SetInertia(Jm); s.Add(arm)
    z = chrono.ChVector3d(0,0,1)
    c1 = chrono.ChShaftBodyRotation(); c1.Initialize(sh_shell, shell, z); s.Add(c1)
    c2 = chrono.ChShaftBodyRotation(); c2.Initialize(sh_rotor, rotor, z); s.Add(c2)
    pl = chrono.ChShaftsPlanetary(); pl.Initialize(arm, sh_rotor, sh_shell); pl.SetTransmissionRatios(1, -beta, beta-1); s.Add(pl)
    s.SetSolverType(solver)
    if solver in (chrono.ChSolver.Type_PSOR, chrono.ChSolver.Type_APGD, chrono.ChSolver.Type_BARZILAIBORWEIN):
        s.GetSolver().AsIterative().SetMaxIterations(iters); s.GetSolver().AsIterative().SetTolerance(1e-12)
    n = round(0.1/dt)
    for k in range(n): s.DoStepDynamics(dt)
    I = 1.44e-5 + beta**2*Jm + shaft_I*0
    return omega(rotor)/(0.01/I*s.GetChTime()), arm.GetPosDt()/(beta*omega(rotor)) if omega(rotor) else 0, omega(shell)
for name in () and ('Type_PSOR','Type_APGD','Type_BARZILAIBORWEIN','Type_SPARSE_LU','Type_SPARSE_QR','Type_MINRES','Type_GMRES'):
    st = getattr(chrono.ChSolver, name, None)
    if st is None: print(name,'missing'); continue
    for sI in (1e-12, 1e-6):
        try: print(name, sI, ['%.4g'%x for x in run(st, sI)])
        except Exception as e: print(name, sI, 'ERR', e)
print('--- PSOR shaft inertia sweep, fixed shell, dt 1e-4 and 1e-5')
for sI in (1e-7, 1e-8, 1e-9, 1e-10):
    for dt in (1e-4, 1e-5):
        print(sI, dt, ['%.5g'%x for x in run(chrono.ChSolver.Type_PSOR, sI, dt=dt)])
print('--- free shell: momentum check')
