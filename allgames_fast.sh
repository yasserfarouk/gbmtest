#!/bin/bash

dataset=${1:-all}
shift
BASE=${2:-$HOME/code/papers/current/2024aamasj}
shift
DST=${BASE}/results
raise="--raise-exceptions"
renamecab=""
game=everything
s=mean
if [[ $dataset == "final" ]]; then
	python src/game.py --dataset=final  --resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="symmetric" --unknown-order $@
	python src/game.py --dataset=final  --resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="asymmetric" --no-unknown-order $@
else
if [[ $dataset == "all" ]]; then
	python src/game.py --dataset=final  --resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="symmetric" --unknown-order $@
	python src/game.py --dataset=final  --resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="asymmetric" --no-unknown-order $@
	for db in 2010 2012 2015finalists;  do
		python src/game.py --dataset=$db   --resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="symmetric" --unknown-order $@
		python src/game.py --dataset=$db  	--resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="asymmetric" --no-unknown-order $@
	done

	for db in 2010finalists 2011;  do
		python src/game.py --dataset=$db   --resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="symmetric" --unknown-order $@
		python src/game.py --dataset=$db  	--resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="asymmetric" --no-unknown-order $@
	done

	for db in 2016;  do
		python src/game.py --dataset=$db   --resolution=100 --generations=400 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="symmetric" --unknown-order $@
		python src/game.py --dataset=$db  	--resolution=100 --generations=400 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="asymmetric" --no-unknown-order $@
	done
	for db in 2018finalists 2016finalists  2018;  do
		python src/game.py --dataset=$db   --resolution=100 --generations=800 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="symmetric" --unknown-order $@
		python src/game.py --dataset=$db  	--resolution=100 --generations=800 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="asymmetric" --no-unknown-order $@
	done
	for db in 2013 2015 2017finalists;  do
		python src/game.py --dataset=$db   --resolution=100 --generations=1000 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="symmetric" --unknown-order $@
		python src/game.py --dataset=$db  	--resolution=100 --generations=1000 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="asymmetric" --no-unknown-order $@
	done
	for db in 2017;  do
		python src/game.py --dataset=$db   --resolution=100 --generations=3000 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="symmetric" --unknown-order $@
		python src/game.py --dataset=$db  	--resolution=100 --generations=3000 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="asymmetric" --no-unknown-order $@
	done

	# for db in 2024finalists 2024;  do
	# 	python src/game.py --dataset=$db   --resolution=100 --generations=300 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="symmetric" --unknown-order --no-assert-equal-row-col --remove-time $@
	# 	python src/game.py --dataset=$db  	--resolution=100 --generations=300 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="asymmetric" --no-unknown-order --no-assert-equal-row-col --remove-time $@
	# done

    # for game in everything tau; do
    #     python src/game.py --dataset=all --stat=${s} --name-stem=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --resolution=100 --generations=1000_000 --max-cores=-1 --unknown-order --name-stem="symmetric-${s}" $@
    #     python src/game.py --dataset=all --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --resolution=1 --generations=10_000 --max-cores=-1 --no-unknown-order --name-stem="asymmetric" $@
    # done
    # for game in taunative adapters; do
    #     python src/game.py --dataset=all --stat=${s} --name-stem=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --resolution=100 --generations=10_000_000 --max-cores=-1 --unknown-order --name-stem="symmetric-${s}" $@
    #     python src/game.py --dataset=all --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --resolution=1 --generations=10_000 --max-cores=-1 --no-unknown-order --name-stem="asymmetric" $@
    # done
else
	python src/game.py --dataset=${dataset}finalists  --resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="symmetric" --unknown-order $@
	python src/game.py --dataset=${dataset}finalists  --resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="asymmetric" --no-unknown-order $@
	python src/game.py --dataset=${dataset}  --resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="symmetric" --unknown-order $@
	python src/game.py --dataset=${dataset}  --resolution=100 --generations=600 ${raise} --stat=${s} --game=${game} --solver=any --no-overwrite-data-files --correct-reading-errors $renamecab --max-cores=-1 --name-stem="asymmetric" --no-unknown-order $@
fi
fi
cp -r figs/games "${DST}/"
