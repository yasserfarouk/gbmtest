#!/usr/bin/env bash
# generates all figures
# dst="$HOME/code/papers/current/2024aaai/AnonymousSubmission/LaTeX/results/"

dst=${1:-"$HOME/code/papers/current/2024aamasj/results"}
shift
mkdir -p "$dst" 2>/dev/null
python src/helpers/scalability.py serverclean/final/final.csv --timelimit --rounds --verbose --line-plot --no-show --output="${dst}/scalability"
# python src/helpers/scalability.py serverclean/final/y0/final0.csv --timelimit --rounds --verbose --line-plot --no-show --output="${dst}/scalability" --condition="Session Type"
# for year in 2024; do
# 	python src/helpers/scalability.py serverclean/y${year}/y${year}.csv --timelimit --rounds --verbose --line-plot --no-show --output="${dst}/scalability${year}"
# 	python src/helpers/scalability.py serverclean/y${year}/y${year}.csv --timelimit --rounds --verbose --line-plot --no-show --output="${dst}/scalability${year}" --condition="Session Type"
# done
# python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-timelimit --verbose --line-plot --no-show --output="${dst}/scalability"
# python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-rounds --no-show --verbose --line-plot --output="${dst}/scalability"
# python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-timelimit --verbose --no-line-plot --no-show --output="${dst}/scalability"
# python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-rounds --no-show --verbose --no-line-plot --output="${dst}/scalability"
# python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-timelimit --verbose --line-plot --no-show --output="${dst}/scalability" --condition="Session Type"
# python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-rounds --no-show --verbose --line-plot --output="${dst}/scalability" --condition="Session Type"
# python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-timelimit --verbose --no-line-plot --no-show --output="${dst}/scalability" --condition="Session Type"
# python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-rounds --no-show --verbose --no-line-plot --output="${dst}/scalability" --condition="Session Type"
