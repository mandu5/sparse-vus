#!/bin/zsh
# usage: build.sh outdir [dir with scale_*.tex, when_table.tex and bench_table.tex]. Builds away from the source tree.
set -e; H=${0:a:h}; O=$1; G=${2:-$H}; mkdir -p $O; cp -r $H/main.tex $H/refs.bib $H/acmart.cls $H/ACM-Reference-Format.bst $H/figures $O; cp $G/{scale_table,when_table,bench_table,scale_numbers}.tex $O
cd $O; export PATH=~/Library/TinyTeX/bin/universal-darwin:$PATH
for c in "pdflatex -interaction=nonstopmode main" "bibtex main" "pdflatex -interaction=nonstopmode main" "pdflatex -interaction=nonstopmode main"; do ${=c} > build.log 2>&1 || true; done
! grep -n "^!\|undefined" main.log; grep "Output written" main.log; grep -c "^Overfull" main.log || true
