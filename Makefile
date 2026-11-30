EMACS ?= emacs

.PHONY: book week clean check-python

book:
	$(EMACS) --batch --visit=index.org --eval "(require 'ox-latex)" --eval "(org-latex-export-to-pdf)"

# Usage: make week N=04
week:
	@test -n "$(N)" || (echo "Usage: make week N=01"; exit 2)
	cd weeks && $(EMACS) --batch --visit=week-$(N)-*.org --eval "(require 'ox-latex)" --eval "(org-latex-export-to-pdf)"

clean:
	find . -type f \( -name '*.aux' -o -name '*.bbl' -o -name '*.blg' -o -name '*.log' -o -name '*.out' -o -name '*.toc' -o -name '*.synctex.gz' \) -delete
	find . -type f \( -name '*.pdf' -o -name '*.tex' \) -delete

check-python:
	python -c "import networkx as nx, numpy as np; print('NetworkX', nx.__version__, '| NumPy', np.__version__)"
