#!/bin/bash

BASE=${1:-"$HOME/code/papers/current/2024ijcai"}
DST=${BASE}/results
python src/game.py --dataset=final --stat=mean --name-stem=mean --game=everything --solver=any --no-overwrite-data-files --correct-reading-errors --rename-cab  --egt --ficticious --no-fixation $@
cp -r figs/ijcai/games "${DST}/games"
