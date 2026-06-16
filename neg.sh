#!/bin/sh
# Tries a negotiation on a given year, scenario for given negotiators
year=$1
scenario="./scenarios/y20${year}/$(ls scenarios/y20${1} | grep ${2})"
shift
shift
n1=$1
shift
n2=$1
shift
negotiate ${scenario} --path=`pwd`/src/helpers --extend-negotiators -v --no-stats -p sao -n ${n1} -n ${n2} --plot ${@}
