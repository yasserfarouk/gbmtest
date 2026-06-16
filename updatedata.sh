#!/bin/bash

compile.sh -irGF -p"2010 2011 2012 2013 2015 2016 2017 2018"
compile.sh -irGf -P
compile.sh -irF -t 3 -T 3 -p2024
python src/make_finalist_datasets.py
