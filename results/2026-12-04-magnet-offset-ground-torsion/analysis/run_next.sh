#!/bin/zsh
cd /Users/vchacher/Documents/GitHub/granulobot_researchproject
source "$(conda info --base)/etc/profile.d/conda.sh" && conda activate chrono
C=configs/ring6_oscillating.json
make sim NAME=offset/dt2.5e-5 ARGS="--params $C --dt 2.5e-5 --duration 4 --no-gif" > runs/offset/dt2.5e-5.log 2>&1 &
make sim NAME=offset/mu_ground_0.05 ARGS="--params runs/offset/mu_ground_0.05.json.params --dt 1e-4 --duration 4 --no-gif" > runs/offset/mu_ground_0.05.log 2>&1 &
make sim NAME=offset/mu_ground_0.2 ARGS="--params runs/offset/mu_ground_0.2.json.params --dt 1e-4 --duration 4 --no-gif" > runs/offset/mu_ground_0.2.log 2>&1 &
make replay CSV=runs/offset/no_ground.csv > runs/offset/no_ground_replay.log 2>&1 &
wait
echo ALL DONE
