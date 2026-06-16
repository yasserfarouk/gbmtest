#!/usr/bin/env sh

years=${1:-"2010 2011 2012 2013 2014 2015 2016 2017 2018 2024"}
shift
finalists="--no-finalists-only"
if [[ "$year" =~ ^(2015|2016)$ ]]; then
	finalists="--finalists-only"
fi
for year in $years; do
	python src/experiment.py --done=results --aoyear="${year}" --ao=none --year="${year}" --f0=-1 --f1=-1 --title="Per Year ${year}" --done=results --done=serverclean --path="results/y${year}" ${finalists} "$@"&
done
