import sys
sys.path.insert(0, '/Users/vchacher/Documents/GitHub/granulobot_researchproject/src')
from granulobot.chrono_env import chrono, omega
s = chrono.ChSystemNSC(); s.SetGravitationalAcceleration(chrono.ChVector3d(0,0,0))
shell = chrono.ChBody(); shell.SetFixed(True); s.AddBody(shell)
rotor = chrono.ChBody(); rotor.SetInertiaXX(chrono.ChVector3d(1e-5,1e-5,1e-5)); s.AddBody(rotor)
rotor.SetRot(chrono.QuatFromAngleZ(1.0))
rev = chrono.ChLinkMotorRotationTorque(); rev.Initialize(rotor, shell, chrono.ChFramed(chrono.ChVector3d(0,0,0)))
rev.SetTorqueFunction(chrono.ChFunctionConst(0)); s.AddLink(rev)
rotor.SetAngVelParent(chrono.ChVector3d(0,0,-10))
for k in range(20001):
    if k % 5000 == 0: print(s.GetChTime(), rev.GetMotorAngle(), 'expected', -10*s.GetChTime())
    s.DoStepDynamics(1e-4)
