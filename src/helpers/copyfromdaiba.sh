#!/usr/bin/env bash

SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )

DATE=$(date +%Y%m%d%H%M%S)
# rand=$(cat /dev/urandom | tr -cd [:alnum:] | head -c 4)
ID=$DATE
src=server
currentdir=$(pwd)

echo "Will save old server data to ${src}${ID}"
echo "Leaving $(pwd)"
cd ${SCRIPT_DIR}/../.. || exit
echo "Entering $(pwd)"
mv "${src}" "${src}${ID}" 2>/dev/null
mkdir "${src}"
cd "${src}" || exit
echo "Entering $(pwd)"
echo "Copying old final from common HD"
scp -r -i ~/.ssh/daiba_rsa "yasser@192.168.101.15:/export/home/yasser/code/papers/aaai2023code/serverclean/*.csv" .
for file in *.csv
do
    mv "$file" "${file}/.csv/_orig.csv" 2>/dev/null
done
cd "${currentdir}" || exit
"${SCRIPT_DIR}"/continue_daiba.sh
