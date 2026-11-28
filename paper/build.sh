#!/bin/sh
# Build paper/confidence_cartography_v1.2.pdf from the markdown source (pandoc + xelatex).
set -e
cd "$(dirname "$0")"
pandoc confidence_cartography_v1.2.md -s -o confidence_cartography_v1.2.tex \
  --pdf-engine=xelatex -V documentclass=article -V fontsize=11pt -V geometry:margin=1in \
  -V mainfont=texgyrepagella -V mainfontoptions=Extension=.otf -V mainfontoptions=UprightFont=*-regular -V mainfontoptions=BoldFont=*-bold -V mainfontoptions=ItalicFont=*-italic -V mainfontoptions=BoldItalicFont=*-bolditalic -V colorlinks=true -V linkcolor=black -V urlcolor=blue \
  -V header-includes='\usepackage{etoolbox}\AtBeginEnvironment{longtable}{\small\setlength{\tabcolsep}{3.5pt}}\setlength{\emergencystretch}{3em}\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}'
latexmk -xelatex -interaction=nonstopmode -halt-on-error confidence_cartography_v1.2.tex >/dev/null 2>&1
# zero-warning check
if grep -E 'LaTeX Warning|Package .*Warning|Class .*Warning|Overfull|Underfull|Missing character|Warning--' confidence_cartography_v1.2.log; then echo 'LATEX WARNINGS PRESENT'; exit 1; else echo 'zero LaTeX warnings'; fi
latexmk -c confidence_cartography_v1.2.tex >/dev/null 2>&1 || true
