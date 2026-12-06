#!/bin/zsh
cd /Users/vchacher/Documents/GitHub/granulobot_researchproject
source "$(conda info --base)/etc/profile.d/conda.sh" && conda activate chrono
C=configs/ring6_oscillating.json
make sim NAME=offset/free_bearing_off ARGS="--params runs/offset/free_bearing_off.json.params --dt 1e-4 --duration 4 --no-gif" > runs/offset/free_bearing_off.log 2>&1 &
make sim NAME=offset/wheel_bearing_off ARGS="--params runs/offset/wheel_bearing_off.json.params --dt 1e-4 --duration 4 --no-gif" > runs/offset/wheel_bearing_off.log 2>&1 &
make sim NAME=offset/no_ground ARGS="--params $C --no-ground --dt 1e-4 --duration 4 --no-gif" > runs/offset/no_ground.log 2>&1 &
make sim NAME=offset/dt5e-5 ARGS="--params $C --dt 5e-5 --duration 4 --no-gif" > runs/offset/dt5e-5.log 2>&1 &
wait
echo ALL DONE
