#!/usr/bin/env sh

year=${1}
shift
finalists=""
base="${SCRIPT_DIR}/${basefolder}"
donefolder="serverclean"
if  [ -n "$prepare" ]; then
	# Prepare domains if not already prepared
	if [ ${year} -eq  0 ]; then
		donefolder="serverclean/final.csv"
	else
		donefolder="serverclean/y${year}/y${year}.csv"
	fi
fi
python src/experiment.py --done=results --aoyear="${year}" --ao=none --year="${year}" --f0=-1 --f1=-1 --title="Per Year ${year}" --done=results --done=serverclean --path="results/y${year}" --finalists-only "$@"
if [[ "$year" =~ (2015|2016)$ ]]; then
	python src/experiment.py --done=results --aoyear="${year}" --ao=none --year="${year}" --f0=-1 --f1=-1 --title="Per Year ${year}" --done=results --done=serverclean --path="results/y${year}" --no-finalists-only "$@"
fi
