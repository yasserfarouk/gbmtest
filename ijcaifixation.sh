#!/bin/bash

BASE=${1:-"$HOME/code/papers/current/2024ijcai"}
DST=${BASE}/results
for s in mean; do
    for game in everything taunative tau; do
        python src/game.py --dataset=all --stat=${s} --name-stem=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors --rename-cab --resolution=2 --generations=10_000 --no-egt --no-equilibria --no-moran --fixation --max-cores=-1 $@
    done;
done
cp -r figs/ijcai/games/moran "${DST}/games/moran"
