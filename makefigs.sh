#!/usr/bin/env bash
# generates all figures

# SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
usage() {                                 # Function: Print a help message.
	echo "Usage: $("basename $0") [-p peryears] [-y years] -P -Y [-t trials] [-d destination] [-s source] [-e] [-Q] [-q]"
    echo "   -P: No Per-Year runs"
    echo "   -Y: No main experiment runs"
    echo "   -p: Years to use for per year. Pass as a spaces separated list. Default is 2010 to 2016 except 2014"
	echo "   -y: Years to use for the main experiment. Pass as a space separated list.0 is for combined experiment (all years together). Default is '0 2010 2011 2012 2013 2015 2016 2022'"
	echo "   -t: Number of trials per combination to use"
	echo "   -d: destination folder to save everything"
	echo "   -s: source for data"
	echo "   -e: Creates tables and stats (slowest)"
	echo "   -Q: No tables and stats and saves individual figs for everything (middle speed)"
	echo "   -q: No tables and stats and no individual figs for stats combined in the stats figure (fastest, least clutter)"

}
exit_abnormal() {
  usage
  exit 1
}
DATE=$(date +%Y%m%d%H%M%S)
# years to run all negotiators per-year experiments on
peryears="2010 2011 2012 2013 2015 2016"
# years to run winners only per-year experiments (0 means the main experiment with all years together)
years="2010 2011 2012 2013 2015 2016 2017 2019 2020 2022 0"
dst="$HOME/code/papers/current/2023ijcai/experimentfigs"
data="serverclean"
trials=3
quickness="q"
while getopts "PYqQep:y:d:s:t:" options; do
  case "${options}" in
    d) dst="${OPTARG}" ;;
    s) data="${OPTARG}" ;;
    t) trials="${OPTARG}" ;;
    y) years="${OPTARG}" ;;
    Y) years="" ;;
    P) peryears="" ;;
    q) quickness="q" ;;
    Q) quickness="Q" ;;
    e) quickness="" ;;
    p) peryears="${OPTARG}" ;;
    \?)
      echo "Error: -${OPTARG} requires an argument."
      exit_abnormal
      ;;
    :)
      echo "Error: -${OPTARG} requires an argument."
      exit_abnormal
      ;;
    *)
      exit_abnormal
      ;;
  esac
done

if [ -d "${dst}" ]; then
	mv "${dst}" "${dst}${DATE}"
fi
rm -rf "${dst}"
mkdir -p "${dst}/data"

function generate_figs(){
	# Arguments year, data_file to use, quickness
	# quickness can b:
	# Q: Quick No no stats, not tables, no t
	# q: Quicker: No individual figs, no sta
	local year=${1}
	local data_file=${2}
	local quickness=${3}
	local name=${4}
	local peryearrun=${5}
	local excludetiming="-T"
	if [ -z "${year}" ]; then
		return 0
	fi
	cp -r "${data_file}" "${dst}/data"
	if [ "${year}" -eq 0 ] ; then
		excludetiming=""
	fi

	if [ -n "${peryearrun}" ]; then
		# PER YEAR RUN
		# run with shortening
		echo "--- Year ${year} from ${data_file} ($name) (shortened) ---"
		src/eval.sh -${quickness}s -O -f "${data_file}" -y "${year}" -r "${dst}" -t "${trials}" ${excludetiming}
		# run all pure (only agent view is to be calculated here)
		echo "--- Year ${year} from ${data_file} ($name) (ALL Pure) Per Year Run ---"
		src/eval.sh -${quickness}sPA - O -f "${data_file}" -y "${year}" -r "${dst}" -t "${trials}" ${excludetiming}
	else
		# run with shortening
		echo "--- Year ${year} from ${data_file} ($name) (shortened) ---"
		src/eval.sh -${quickness}s -f "${data_file}" -y "${year}" -r "${dst}" -t "${trials}" ${excludetiming}
		# run without shortening
		echo "--- Year ${year} from ${data_file} ($name) (long names) ---"
		src/eval.sh -${quickness} -f "${data_file}" -y "${year}" -r "${dst}" -t "${trials}" ${excludetiming}
		# run TAU pure (only agent view is to be calculated here)
		echo "--- Year ${year} from ${data_file} ($name) (TAU Pure) ---"
		src/eval.sh -${quickness}spA -f "${data_file}" -y "${year}" -r "${dst}" -t "${trials}" ${excludetiming}
		# run without adapters (only agent view is to be calculated here)
		echo "--- Year ${year} from ${data_file} ($name) (No Adapted Agents) ---"
		src/eval.sh -${quickness}szA -f "${data_file}" -y "${year}" -r "${dst}" -t "${trials}" ${excludetiming}
		# run without TAU variants (only agent view is to be calculated here)
		echo "--- Year ${year} from ${data_file} ($name) (No TAU Variant Agents) ---"
		src/eval.sh -${quickness}sVA -f "${data_file}" -y "${year}" -r "${dst}" -t "${trials}" ${excludetiming}
	fi

	if [ "${year}" -eq 0 ] ; then
		# run multilateral
		echo "--- Year ${year} from ${data_file} ($name) (Multilateral shortened) ---"
		src/eval.sh -${quickness}ms -f "${data_file}" -y "${year}" -r "${dst}" -t "${trials}" -T
		echo "--- Year ${year} from ${data_file} ($name) (Multilateral long names) ---"
		src/eval.sh -${quickness}m -f "${data_file}" -y "${year}" -r "${dst}" -t "${trials}" -T
		# # run bilateral
		echo "--- Year ${year} (Bilateral shortened) ---"
		src/eval.sh -${quickness}bs -f "${data_file}" -y "${year}" -r "${dst}" -t "${trials}" -T
		echo "--- Year ${year} (Bilateral long names) ---"
		src/eval.sh -${quickness}b -f "${data_file}" -y "${year}" -r "${dst}" -t "${trials}" -T
	fi
}

# generate figs counting repeated exceptions as failures (this is may be unfair to strategies that do fail because the failure may be caused by an implementation detail)
for year in ${peryears}; do
	generate_figs "${year}" "${data}/y${year}" "${quickness}" "count exceptions" "peryear"
done
# generate figs ignoring repeated exceptions (this is unfair to strategies that do not fail)
for year in ${peryears}; do
	generate_figs "${year}" "${data}/y${year}" "${quickness}E" "ignore exceptions" "peryear"
done
# generate figs ignoring repeated exceptions and removing incomplete domains completely (this fair to everyone but reduces the number of domains effectively used)
for year in ${peryears}; do
	generate_figs "${year}" "${data}/y${year}" "${quickness}RE" "remove  incomplete" "peryear"
done
# generate figs counting repeated exceptions as failures (this is may be unfair to strategies that do fail because the failure may be caused by an implementation detail)
for year in ${years}; do
	generate_figs "${year}" "${data}/final/y${year}" "${quickness}" "count exceptions"
done
# generate figs ignoring repeated exceptions (this is unfair to strategies that do not fail)
for year in ${years}; do
	generate_figs "${year}" "${data}/final/y${year}" "${quickness}E" "ignore exceptions"
done
# generate figs ignoring repeated exceptions and removing incomplete domains completely (this fair to everyone but reduces the number of domains effectively used)
for year in ${years}; do
	generate_figs "${year}" "${data}/final/y${year}" "${quickness}RE" "remove incomplete"
done

python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-timelimit --verbose --line-plot --no-show --output="${dst}/scalability"
python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-rounds --no-show --verbose --line-plot --output="${dst}/scalability"
python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-timelimit --verbose --no-line-plot --no-show --output="${dst}/scalability"
python src/helpers/scalability.py serverclean/final/y0/final0.csv --no-rounds --no-show --verbose --no-line-plot --output="${dst}/scalability"
