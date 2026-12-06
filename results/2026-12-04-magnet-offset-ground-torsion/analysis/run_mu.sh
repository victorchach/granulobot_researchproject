#!/bin/zsh
cd /Users/vchacher/Documents/GitHub/granulobot_researchproject
source "$(conda info --base)/etc/profile.d/conda.sh" && conda activate chrono
make sim NAME=offset/mu_ground_005 ARGS="--params runs/offset/mu_ground_0.05.json.params --dt 1e-4 --duration 4 --no-gif" > runs/offset/mu_ground_005.log 2>&1 &
make sim NAME=offset/mu_ground_020 ARGS="--params runs/offset/mu_ground_0.2.json.params --dt 1e-4 --duration 4 --no-gif" > runs/offset/mu_ground_020.log 2>&1 &
wait
echo ALL DONE
