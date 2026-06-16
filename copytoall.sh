#!/bin/bash
file=${1}
year=${2:-2024}
echo "Will save ${file} to ${year} under serverclean/y${year} in all servers"
for s in 11 13 14 16 17 18; do
	scp -i ~/.ssh/id_rsa ${file} yasser@192.168.101.${s}:/data/yasser/aaai2023code/serverclean/y${year}/
done
