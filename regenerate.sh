#!/usr/bin/env bash

# src/helpers/copyfromdaiba.sh
echo "======================================"
echo "I   Running For finalist Agents      I"
echo "======================================"
compile.sh -irN
rm -rf serverclean_finalists
mv serverclean serverclean_finalists
python remove_common_missing.py --base=serverclean_finalists
echo "======================================"
echo "I   Running For Genius10 Agents      I"
echo "======================================"
compile.sh -irG
rm -rf serverclean_genius10
mv serverclean serverclean_genius10
python remove_common_missing.py --base=serverclean_genius10
echo "======================================"
echo "I  Plotting For Genius10 Agents      I"
echo "======================================"
cp -r serverclean_genius10 serverclean
aaaifigs.sh
echo "======================================"
echo "I  Plotting For finalist Agents       I"
echo "======================================"
cp -r serverclean_finalists serverclean
aaaifigsfinalists.sh
echo "======================================"
echo "I           Recompiling              I"
echo "======================================"
cd $HOME/code/papers/submitted/2024aaai/AnonymousSubmission/LaTeX/appendix
pdflatex appendix.tex
pdflatex appendix.tex
pdflatex appendix.tex
cd $HOME/code/papers/submitted/2024aaai/AnonymousSubmission/LaTeX
pdflatex yasser_2024aaai.tex
pdflatex yasser_2024aaai.tex
pdflatex yasser_2024aaai.tex
