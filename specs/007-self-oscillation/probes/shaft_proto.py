import sys, math
sys.path.insert(0, '/Users/vchacher/Documents/GitHub/granulobot_researchproject/src')
from granulobot.chrono_env import chrono, omega
s = chrono.ChSystemNSC()
s.SetGravitationalAcceleration(chrono.ChVector3d(0,0,0))
shell = chrono.ChBody(); shell.SetMass(0.044); shell.SetInertiaXX(chrono.ChVector3d(1e-4,1e-4,3.5e-5)); shell.SetFixed(True); s.AddBody(shell)
rotor = chrono.ChBody(); rotor.SetMass(0.036); rotor.SetInertiaXX(chrono.ChVector3d(1e-5,1e-5,1.44e-5)); s.AddBody(rotor)
frame = chrono.ChFramed(chrono.ChVector3d(0,0,0))
rev = chrono.ChLinkMotorRotationTorque(); rev.Initialize(rotor, shell, frame)
f = chrono.ChFunctionConst(0.01); rev.SetTorqueFunction(f); s.AddLink(rev)
beta, Jm = 379.0, 1e-7
sh_shell = chrono.ChShaft(); sh_shell.SetInertia(1e-12); s.Add(sh_shell)
sh_rotor = chrono.ChShaft(); sh_rotor.SetInertia(1e-12); s.Add(sh_rotor)
arm = chrono.ChShaft(); arm.SetInertia(Jm); s.Add(arm)
z = chrono.ChVector3d(0,0,1)
c1 = chrono.ChShaftBodyRotation(); c1.Initialize(sh_shell, shell, z); s.Add(c1)
c2 = chrono.ChShaftBodyRotation(); c2.Initialize(sh_rotor, rotor, z); s.Add(c2)
pl = chrono.ChShaftsPlanetary(); pl.Initialize(arm, sh_rotor, sh_shell); pl.SetTransmissionRatios(1, -beta, beta-1); s.Add(pl)
s.SetSolverType(chrono.ChSolver.Type_PSOR); s.GetSolver().AsIterative().SetMaxIterations(1000); s.GetSolver().AsIterative().SetTolerance(1e-12)
dt = 1e-4
for k in range(1000): s.DoStepDynamics(dt)
w = omega(rotor); t = s.GetChTime()
I = 1.44e-5 + beta**2*Jm
print('t', t, 'w_rotor', w, 'expected', 0.01/I*t, 'ratio', w/(0.01/I*t))
print('arm speed', arm.GetPosDt(), 'expected', beta*w)
print('motor angle', rev.GetMotorAngle(), 'rotor angle', w*t/2)
print('sh_rotor', sh_rotor.GetPosDt(), 'sh_shell', sh_shell.GetPosDt())
print('ncons', s.GetNumConstraints(), 'solver', s.GetSolver().GetType())
