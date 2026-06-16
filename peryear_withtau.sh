#!/usr/bin/env sh

year=${1}
shift


finalists="--no-finalists-only"
if [[ "$year" =~ ^(2015|2016)$ ]]; then
    finalists="--finalists-only"
fi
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
python src/experiment.py --aoyear="${year}" --done=results --done=serverclean --ao=none --genius10 --year="${year}" --f0=-1 --f1=-1 --title="Per Year ${year}" --path="results/y${year}" --fast-start --n-retries=3 --timelimit-final-retry --no-ignore-common-failures --save-agreement --unique-file-name --allcombinations --add-cab-war $@
