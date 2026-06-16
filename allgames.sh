#!/bin/bash

BASE=${1:-"$HOME/code/papers/current/2024aamasj"}
shift
DST=${BASE}/results
for s in mean median; do
    for p in agg Domain; do
        for game in everything taunative tau adapters; do
            python src/game.py --stat=${s} --name-stem=${s} --game=${game} --per="${p}" --solver=any --no-overwrite-data-files --correct-reading-errors --rename-cab  --no-fixation --no-ficticious $@
        done;
    done
done
cp -r figs/games "${DST}/games"
