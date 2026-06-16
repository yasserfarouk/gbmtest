#!/bin/bash
path=${1:-$HOME/code/papers/current/2024aamasj}
updatedata.sh
rm -rf ${path}/results
allfigs.sh all ${path}
allgames_fast.sh all ${path}
# scalability.sh
