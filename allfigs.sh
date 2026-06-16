#!/usr/bin/env bash
# generates all figures for paper Generalized Bargaining Protocols

DATASET=${1:-all}
shift
BASE=${1:-"$HOME/code/papers/current/2024aamasj"}
shift
DST=${BASE}/results
python src/allfigs.py --dataset=$DATASET --name-stem=everything # --rename-cab --remove-cab-vs-war
python src/allstats.py --dataset=$DATASET --cabwar --name-stem=everything # --rename-cab --remove-cab-vs-war
python src/allstats.py --dataset=$DATASET --cabwar --no-cabwar-pure --name-stem=cabwarnopure # --rename-cab --remove-cab-vs-war
python src/ajcaifigs.py --dataset=$DATASET --rename-cab $@
scalability.sh
# python src/ijcaistats.py --dataset=all --no-cabwar --name-stem=adapter --rename-cab
# python src/ijcaifigs.py --dataset="all" --no-cabwar --name-stem="adapter" --rename-cab
# python src/ijcaifigs.py --dataset="all" --remove-aop --name-stem="tau_only" --rename-cab
# python src/ijcaifigs.py --dataset="all" --no-adapters --name-stem="tau_native" --rename-cab
# python src/ijcaifigs.py --dataset="all" --no-adapters --tau-pure --name-stem="tau_pure" --rename-cab
cp -r figs/ijcai "$DST"
cp -r figs/ajcai "$DST"
