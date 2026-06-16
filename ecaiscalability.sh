#!/usr/bin/env bash
# generates all figures

DST=${1:-"$HOME/code/papers/current/2025ecai_adapter/results"}
shift
mkdir -p "$DST" 2>/dev/null
python src/helpers/scalability.py serverclean/final/final.csv --tau=all --ao=all --exclude=WAR --exclude=CAR --exclude=CAB --timelimit --rounds --verbose --line-plot --no-show --output="${DST}/scalability"

# cp -r figs/scalability "$DST"
