import sys
sys.path.insert(0, '/Users/vchacher/Documents/GitHub/granulobot_researchproject/src')
from granulobot.chrono_env import chrono, omega
def run(sI, dt, fix_rotor, iters=1000):
    s = chrono.ChSystemNSC(); s.SetGravitationalAcceleration(chrono.ChVector3d(0,0,0))
    Is, Ir, beta, Jm = 3.5e-5, 1.44e-5, 379.0, 1e-7
    shell = chrono.ChBody(); shell.SetInertiaXX(chrono.ChVector3d(1e-4,1e-4,Is - sI)); s.AddBody(shell)
    rotor = chrono.ChBody(); rotor.SetInertiaXX(chrono.ChVector3d(1e-5,1e-5,Ir - sI)); rotor.SetFixed(fix_rotor); s.AddBody(rotor)
    rev = chrono.ChLinkMotorRotationTorque(); rev.Initialize(rotor, shell, chrono.ChFramed(chrono.ChVector3d(0,0,0)))
    rev.SetTorqueFunction(chrono.ChFunctionConst(0.01)); s.AddLink(rev)
    a = chrono.ChShaft(); a.SetInertia(sI); s.Add(a)
    b = chrono.ChShaft(); b.SetInertia(sI); s.Add(b)
    arm = chrono.ChShaft(); arm.SetInertia(Jm); s.Add(arm)
    z = chrono.ChVector3d(0,0,1)
    c1 = chrono.ChShaftBodyRotation(); c1.Initialize(a, shell, z); s.Add(c1)
    c2 = chrono.ChShaftBodyRotation(); c2.Initialize(b, rotor, z); s.Add(c2)
    pl = chrono.ChShaftsPlanetary(); pl.Initialize(arm, b, a); pl.SetTransmissionRatios(1, -beta, beta-1); s.Add(pl)
    s.SetSolverType(chrono.ChSolver.Type_PSOR); s.GetSolver().AsIterative().SetMaxIterations(iters); s.GetSolver().AsIterative().SetTolerance(1e-9)
    for k in range(round(0.1/dt)): s.DoStepDynamics(dt)
    t = s.GetChTime()
    if fix_rotor:
        exp = -0.01/(Is + (beta-1)**2*Jm)*t; return omega(shell)/exp
    # both free: total angular momentum ~0 ; relative accel
    M = [[Is + (1-beta)**2*Jm, beta*(1-beta)*Jm],[beta*(1-beta)*Jm, Ir + beta**2*Jm]]
    import numpy as np
    acc = np.linalg.solve(np.array(M), np.array([-0.01, 0.01]))
    return omega(shell)/(acc[0]*t), omega(rotor)/(acc[1]*t)
for sI in (1e-6, 3e-6):
    for dt in (1e-4, 1e-5):
        print(sI, dt, 'rotor fixed', '%.5f'%run(sI, dt, True), 'both free', ['%.5f'%x for x in run(sI, dt, False)])
