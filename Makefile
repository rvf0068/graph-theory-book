EMACS ?= emacs
LATEXMK ?= latexmk
PYTHON ?= python3

.PHONY: book week all-weeks clean check-org-style check-python ci

# Export the master Org file and compile it to PDF, including its bibliography.
book:
	$(EMACS) --batch -Q --visit=index.org --eval "(progn (require 'ox-latex) (org-latex-export-to-latex))"
	$(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error -file-line-error index.tex

# Usage: make week N=04
week:
	@test -n "$(N)" || (echo "Usage: make week N=01"; exit 2)
	@set -eu; cd weeks; set -- week-$(N)-*.org; \
	  test -f "$$1" || (echo "No chapter found for week $(N)"; exit 2); \
	  orgfile="$$1"; base=$$(basename "$$orgfile" .org); \
	  $(EMACS) --batch -Q --visit="$$orgfile" --eval "(progn (require 'ox-latex) (org-latex-export-to-latex))"; \
	  BIBINPUTS=..: $(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error -file-line-error "$$base.tex"

# Compile every weekly source independently, not merely through index.org.
all-weeks:
	@set -eu; for source in weeks/week-*.org; do \
	  base=$$(basename "$$source" .org); \
	  (cd weeks && \
	    $(EMACS) --batch -Q --visit="$$base.org" --eval "(progn (require 'ox-latex) (org-latex-export-to-latex))" && \
	    BIBINPUTS=..: $(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error -file-line-error "$$base.tex"); \
	done

check-org-style:
	$(PYTHON) scripts/check-org-style.py

check-python:
	$(PYTHON) -c "import networkx as nx, numpy as np; print('NetworkX', nx.__version__, '| NumPy', np.__version__)"

# CI builds the book and all stand-alone weekly PDFs.
ci: check-org-style book all-weeks

clean:
	find . -type f \( -name '*.aux' -o -name '*.bbl' -o -name '*.blg' -o -name '*.fdb_latexmk' -o -name '*.fls' -o -name '*.log' -o -name '*.out' -o -name '*.run.xml' -o -name '*.toc' -o -name '*.synctex.gz' \) -delete
	find . -type f \( -name '*.pdf' -o -name '*.tex' \) -delete
