#!/usr/bin/env bash
# generates all figures for paper Generalized Bargaining Protocols

BASE=${1:-"$HOME/code/papers/current/2024ijcai"}
DST=${BASE}/results
python src/ijcaifigs.py --dataset="final" --no-tests --no-add-opposition --no-hists --no-hist-details --name-stem="everything" --rename-cab
# python src/ijcaifigs.py --dataset="final" --no-tests --no-add-opposition --no-hists --no-hist-details --no-weight-effect --no-cabwar --name-stem="adapter" --rename-cab
# python src/ijcaifigs.py --dataset="final" --no-tests --no-add-opposition --no-hists --no-hist-details --no-weight-effect --remove-aop --name-stem="tau_only" --rename-cab
# python src/ijcaifigs.py --dataset="final" --no-tests --no-add-opposition --no-hists --no-hist-details --no-weight-effect --no-adapters --name-stem="tau_native" --rename-cab
# python src/ijcaifigs.py --dataset="final" --no-tests --no-add-opposition --no-hists --no-hist-details --no-weight-effect --no-adapters --tau-pure --name-stem="tau_pure" --rename-cab
cp -r figs/ijcai "$DST"
