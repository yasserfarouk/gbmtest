#!/bin/sh
# Runs the given command (must be a string) with timeouts ranging from 15min to 16 hours and then once without any limits

cmd=$1
n=5

# run 10 times with 1.9 hours each ( total 19 hours ).
python restart.py 6840 10 "$cmd"
killall java python

# run 1/4 and 1/2 hours 20 times ( total 15hours )
for t in 900 1800; do
	python restart.py $t 20 "$cmd"
	killall java python
done
# run 1 and 2 hours 10 times ( total 30hours )
for t in 3600 7200; do
	python restart.py $t 10 "$cmd"
	killall java python
done
# run 4, 8, 16 hours 2 times ( total 56hours )
for t in 14400 28800 57600; do
	python restart.py $t 2 "$cmd"
	killall java python
done

# TOTAL TILL NOW IS 5 days. Then run without limits
eval($cmd)
