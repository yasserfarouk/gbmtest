#!/bin/bash
for y in 11 16 15 13 17 18 24; do
	python complete.py serverclean/y20${y}stats --max-cores=-1 --trials=1 --ignore-at-source --ignore-at-output
done
