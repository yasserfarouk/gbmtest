#!/usr/bin/env bash
DATE=$(date +%Y%m%d%H%M%S)
src=server
currentdir=$(pwd)
echo "Entering ${src}"
cd ${src} || exit
for i in 11 13 14 16 17 18 19; do
    echo "Copying from daiba${i}"
    scp -r -i ~/.ssh/daiba_rsa "yasser@192.168.101.$i:/data/yasser/aaai2023code/results/*.csv" .
    for year in 2010 2011 2012 2013 2015 2016 2017 2018; do
        mkdir -p "y${year}"
        mv y${year}*.csv "y${year}" 2>/dev/null
    done
    mkdir -p "final"
    mv *.csv final 2>/dev/null
done
zip -ur server${DATE}.zip */
cd "${currentdir}" || exit
echo "Returning to $(pwd)"
