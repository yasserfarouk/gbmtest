#!/bin/bash
folder=${1}
echo "Will save ${folder} to ${folder} under serverclean in all servers"
for s in 11 13 14 16 17 18; do
	scp -r -i ~/.ssh/id_rsa serverclean/${folder} yasser@192.168.101.${s}:/data/yasser/aaai2023code/serverclean/
done
