#!/bin/bash

SERVER=$1
BASE=$2

mkdir -p _downloads 2>/dev/null
yes ilskhs19 | scp -i ~/.ssh/id_rsa yasser@192.168.101.${SERVER}:/data/yasser/aaai2023code/$BASE/*.csv _downloads
