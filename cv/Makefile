.PHONY: FORCE all check clean combine distclean

export SHELL=/bin/bash

TEXLIVE_BIN ?= /usr/local/texlive/2024/bin/universal-darwin
ifneq ($(wildcard $(TEXLIVE_BIN)/latexmk),)
LATEXMK ?= $(TEXLIVE_BIN)/latexmk
PATH := $(TEXLIVE_BIN):$(PATH)
export PATH
else
LATEXMK ?= latexmk
endif

FILE=main
PYTHON ?= python3

all: $(FILE).pdf

# Using -shell-escape in `latexmk` commands
# because of the package "minted" for typesetting
# listings of code. Remove, if not needed.
%.pdf: %.tex FORCE
	PATH="$(TEXLIVE_BIN):$$PATH" $(LATEXMK) -shell-escape -pdf -f -e '$$pdflatex=q/xelatex -synctex=1 -interaction=nonstopmode %O %S/' $<
	$(PYTHON) check_item_breaks.py $*.items $<
	cp main.pdf ../assets/pdf/cv-nikolaos-pagonas.pdf

# Fails if any CV item (heading, dates, supervisor, description) breaks across
# pages, from the page marks main.tex writes to main.items during the build.
# `make` runs it too, and copies the PDF to the website only if it passes.
check:
	$(PYTHON) check_item_breaks.py $(FILE).items $(FILE).tex

clean:
	$(RM) *.{dvi,aux,log,toc,lof,lol,lot,dlog,bbl,blg,idx,out,tpt,svn}
	$(RM) *.{bcf,run.xml,synctex.gz,items}
	$(RM) *.{nav,snm,vrb,fls,fdb_latexmk} *~ *.bak
	$(RM) -r _minted-*/

distclean: clean
	$(RM) $(FILE).{dvi,ps,pdf} $(FILE_EN).{dvi,ps,pdf} $(FILE_GR).{dvi,ps,pdf}
