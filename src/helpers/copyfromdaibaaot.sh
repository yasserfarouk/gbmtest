#!/usr/bin/env sh

SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )

DATE=$(date +%Y%m%d%H%M%S)
# rand=$(cat /dev/urandom | tr -cd [:alnum:] | head -c 4)
ID=$DATE
src=serveraot
backup=backups
currentdir=$(pwd)

echo "Will save old server data to ${src}${ID}"
echo "Leaving $(pwd)"
cd ${SCRIPT_DIR}/../..
echo "Entering $(pwd)"
mv "${src}" "${src}${ID}" 2>/dev/null
mkdir "${src}"
cd "${src}"
echo "Entering $(pwd)"
echo "Copying old final from common HD"
scp -r -i ~/.ssh/daiba_rsa "yasser@192.168.101.15:/export/home/yasser/code/papers/aaai2023code/servercleanaot/*.csv" .
for file in *.csv
do
    mv "$file" "${file/.csv/_orig.csv}" 2>/dev/null
done
# echo "Copying results from this machine"
# cp ../results/*.csv .
cd "${currentdir}"
currentdir=$(pwd)
echo "Entering ${src}"
cd ${src}
# unzip final.zip
# rm final.zip
for i in 11 13 14 16 17 18 19; do
    echo "Copying from daiba${i}"
    scp -r -i ~/.ssh/daiba_rsa "yasser@192.168.101.$i:/data/yasser/aaai2023code/resultsaot/*.csv" .
    for year in 2010 2011 2012 2013 2015 2016 2017 2018; do
        mkdir -p "y${year}"
        mv y${year}*.csv "y${year}" 2>/dev/null
    done
    mkdir -p "final"
    mv *.csv final 2>/dev/null
done
zip -ur serveraot${DATE}.zip */
cd "${currentdir}"
echo "Returning to $(pwd)"
