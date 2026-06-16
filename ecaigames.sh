#!/bin/bash

BASE=${1:-"$HOME/code/papers/current/2025ecai_adapter"}
shift
DST=${BASE}/results
# for p in agg Domain; do
for p in agg; do
	for s in mean median; do
        for game in aoptau; do
            python src/game.py --stat=${s} --name-stem=${s} --game=${game} --per="${p}" --solver=any --no-overwrite-data-files --correct-reading-errors --rename-cab  --no-fixation --no-ficticious --generations=2000   --no-remove-incomplete-domains --implicit-failures $@
        done;
    done
done
cp -r figs/games "${DST}/games"
