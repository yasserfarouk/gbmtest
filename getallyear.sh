#!/bin/bash
year=${1:-2024}
DST="server$(date +%Y%m%d%H)"
echo "Will collect data for ${year} and save it to $DST"
rm -rf _downloads${year}/*
mkdir -p _downloads${year}/original
mkdir -p _downloads${year}/new
for s in 11 13 14 16 17 18; do
	yes "ilskhs19" | scp -i ~/.ssh/id_rsa yasser@192.168.101.${s}:/data/yasser/aaai2023code/serverclean/y${year}/y${year}*.csv _downloads${year}/original
	yes "ilskhs19" | scp -i ~/.ssh/id_rsa yasser@192.168.101.${s}:/data/yasser/aaai2023code/results/y${year}*.csv _downloads${year}/new
done
mkdir -p ${DST}/server/y${year}
cp -rf _downloads${year}/* ${DST}/server/y${year}
zip -ur ${DST}{$year}.zip ${DST}/server/y${year}
