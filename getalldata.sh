#!/bin/bash

DST="server$(date +%Y%m%d%H)"
mkdir -p _downloads
rm -rf _downloads/*
for s in 11 13 14 16 17 18; do
	getdata.sh $s results
done
mkdir -p ${DST}/server
cp -rf _downloads/* ${DST}/server
zip -ur ${DST}.zip ${DST}/server
