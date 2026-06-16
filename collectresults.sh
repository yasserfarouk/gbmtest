#!/bin/bash

year=${1:-2024}
destfolder=${2:-"serverclean/y${year}/"}
base=${4:-"/data/yasser/aaai2023code"}
servers=${3:-"11 13 14 17"}
dest=${base}/${destfolder}
mkdir -p ${dest}
for i in ${servers}; do
	mkdir -p ${dest}/daiba${i}
	scp yasser@192.168.101.${i}:${base}/results/y${year}*.csv  ${dest}/daiba${i}
done
