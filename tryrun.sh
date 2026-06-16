#!/usr/bin/env bash

SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
usage() {                                 # Function: Print a help message.
	echo "Usage: "
}
exit_abnormal() {
  usage
  exit 1
}
retries="3"
baseresults="results"
rounds="0"
timelimit="0"
domain=""
agent="none"
agent2=""
f0="-1"
f1="-1"
year="0"
tau="none"
tau2=""
norun=""
serial="--no-serial"
output=""
existing=""
existing2=""
existing3=""
existing4=""
existing5=""
existing6=""
verbosity="1"
trials="1"
plot="--no-save-fig"
only2d="--no-only2d"
break="--no-break-on-exception"
ntosavefailure="0"
rtosavefailure="0"
rand_name=""

while getopts "A:ROBpvlrDsz:Z:n:I:i:j:J:k:K:y:d:b:a:f:F:t:T:o:" option; do
  case "${option}" in
		A) retries=${OPTARG} ;;
    d) domain=${OPTARG} ;;
    t) tau=${OPTARG} ;;
    n) trials=${OPTARG} ;;
    T) tau2="--tau=${OPTARG}" ;;
    y) year=${OPTARG} ;;
    a) agent=${OPTARG} ;;
    b) agent2="--ao=${OPTARG}" ;;
    f) f0=${OPTARG} ;;
    F) f1=${OPTARG} ;;
    z) ntosavefailure=${OPTARG} ;;
    Z) rtosavefailure=${OPTARG} ;;
    v) verbosity="5" ;;
    R) rand_name="--rand-result-file" ;;
    B) break="--break-on-exception" ;;
    p) plot="--save-fig" ;;
    i) existing="--done=${OPTARG}" ;;
    I) existing2="--done=${OPTARG}" ;;
    j) existing3="--done=${OPTARG}" ;;
    J) existing4="--done=${OPTARG}" ;;
    k) existing5="--done=${OPTARG}" ;;
    K) existing6="--done=${OPTARG}" ;;
    o) output="--path=${baseresults}/${OPTARG}" ;;
    s) serial="--serial" ;;
    O) only2d="--only2d" ;;
    D) norun="--norun" ;;
    l) timelimit="180" ;;
    r) rounds="1" ;;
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

# echo "src/experiment.py --base=scenarios --domain=${domain} --tau=${tau} ${tau2} --year=${year} --no-extra-peryear-agents --ao=${agent} $agent2 ${norun} --f0=${f0} --f1=${f1}  --timelimit=${timelimit} --rounds=${rounds} ${serial} --no-ignore-common-failures --verbose=${verbosity} ${output} ${existing} ${existing2} ${plot} --trials=${trials} ${break} ${only2d}"
python src/experiment.py --base=scenarios --domain=${domain} --tau=${tau} ${tau2} --year=${year} --no-extra-peryear-agents --ao=${agent} $agent2 ${norun} --f0=${f0} --f1=${f1}  --timelimit=${timelimit} --rounds=${rounds} ${serial} --no-ignore-common-failures --timelimit-final-retry --verbose=${verbosity} ${output} ${existing} ${existing2} ${existing3} ${existing4} ${existing5} ${existing6} ${plot} --round-robin --trials=${trials} ${break} ${only2d} --steps-to-register-failure=${ntosavefailure} --relative-steps-to-register-failure=${rtosavefailure} ${rand_name} --n-retries=${retries}
