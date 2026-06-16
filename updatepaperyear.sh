#!/bin/bash
year=${1:-2024}
rm -rf figs/ijcai/y${year}* 2>/dev/null
# compile.sh -irF -p${year};
# python src/make_finalist_datasets.py --year=${year};
allfigs.sh ${year};
allstats.sh ${year};
allgames_fast.sh ${year};
# scalability.sh
