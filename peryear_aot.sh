#!/usr/bin/env sh
years=${1}
shift

for year in $years; do
	python src/experiment.py --genius10 --aoyear="${year}" --done=resultsaot --done=servercleanaot --tau=none --ao=none --year="${year}" --f0=-1 --f1=-1 --title="Per Year AOt ${year}" --path="resultsaot/y${year}" ${finalists} --fast-start --trials=10 --n-retries=3 --timelimit-final-retry --no-ignore-common-failures --rounds=0 --timelimit=90 "$@"
done
