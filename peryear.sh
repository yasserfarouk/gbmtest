#!/usr/bin/env sh

year=${1}
shift
finalists="--no-finalists-only"
if [[ "$year" =~ ^(2015|2016)$ ]]; then
    finalists="--finalists-only"
fi
base="${SCRIPT_DIR}/${basefolder}"
donefolder="serverclean"
# Prepare domains if not already prepared
if [ ${year} -eq  0 ]; then
	donefolder="serverclean/final.csv"
else
	donefolder="serverclean/y${year}/y${year}.csv"
fi
python src/experiment.py --done=results --done=donefolder --aoyear="${year}" --ao=none --year="${year}" --f0=-1 --f1=-1 --title="Per Year ${year}" --done=results --done=serverclean --path="results/y${year}" --genius10 --add-cab-war --allcombinations --unique-file-name --no-ignore-common-failures --timelimit-final-retry --n-retries=3 ${finalists} "$@"
