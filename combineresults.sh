#!/bin/sh
#
base=${1:-server}
cp results/results*.csv server/final/
cp results/final*.csv server/final/
for year in 2010 2011 2012 2013 2015 2016 2017 2018 2019 2020 2021 2022;
do
	count=`ls -1 y{$year}*.csv 2>/dev/null | wc -l`
	if [ $count != 0 ]
	then
		mkdir -p ${base}/y${year}
		cp results/y${year}*.csv ${base}/y${year}
	fi
done
