#!/usr/bin/env bash
# generates all figures for paper Generalized Bargaining Protocols

DATASET=${1:-all}
shift
BASE=${1:-"$HOME/code/papers/current/2025ecai_adapter"}
shift
DST=${BASE}/results
python src/allfigs.py --tests --dataset="$DATASET" --no-verbose --no-cabwar --hists --remove-mixed --no-separate-pure --remove-war --remove-cab-vs-war --name-stem=ecai  --no-remove-incomplete-domains --implicit-failures
cp -r figs/ecai "$DST"
