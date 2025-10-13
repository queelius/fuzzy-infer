# Makefile for FuzzyInfer technical report
# Requires: pdflatex, bibtex (from texlive-latex-base, texlive-latex-extra)

# Main document
MAIN = technical-report
TEX = $(MAIN).tex
PDF = $(MAIN).pdf
AUX = $(MAIN).aux
LOG = $(MAIN).log
BBL = $(MAIN).bbl
BLG = $(MAIN).blg
OUT = $(MAIN).out

# Build tools
LATEX = pdflatex
BIBTEX = bibtex
RM = rm -f

# Default target
all: $(PDF)

# Build PDF (run twice for cross-references)
$(PDF): $(TEX)
	@echo "Building PDF (first pass)..."
	$(LATEX) -interaction=nonstopmode $(TEX)
	@echo "Building bibliography..."
	-$(BIBTEX) $(MAIN)
	@echo "Building PDF (second pass for references)..."
	$(LATEX) -interaction=nonstopmode $(TEX)
	@echo "Building PDF (final pass)..."
	$(LATEX) -interaction=nonstopmode $(TEX)
	@echo "PDF generated: $(PDF)"

# Quick build (single pass, for testing)
quick: $(TEX)
	$(LATEX) -interaction=nonstopmode $(TEX)

# Clean auxiliary files
clean:
	$(RM) $(AUX) $(LOG) $(BBL) $(BLG) $(OUT) *.toc *.lof *.lot

# Clean everything including PDF
distclean: clean
	$(RM) $(PDF)

# View PDF (tries common PDF viewers)
view: $(PDF)
	@if command -v xdg-open > /dev/null 2>&1; then \
		xdg-open $(PDF); \
	elif command -v evince > /dev/null 2>&1; then \
		evince $(PDF) & \
	elif command -v okular > /dev/null 2>&1; then \
		okular $(PDF) & \
	elif command -v open > /dev/null 2>&1; then \
		open $(PDF); \
	else \
		echo "No PDF viewer found. Please open $(PDF) manually."; \
	fi

# Check if required tools are installed
check-deps:
	@echo "Checking for required tools..."
	@command -v $(LATEX) >/dev/null 2>&1 || { echo "Error: pdflatex not found. Install texlive-latex-base"; exit 1; }
	@command -v $(BIBTEX) >/dev/null 2>&1 || { echo "Error: bibtex not found. Install texlive-latex-base"; exit 1; }
	@echo "All required tools are installed."

# Count words (approximate, excluding LaTeX commands)
wordcount: $(TEX)
	@detex $(TEX) 2>/dev/null | wc -w || echo "Install 'detex' for word counting"

# Help target
help:
	@echo "FuzzyInfer Technical Report - Build System"
	@echo ""
	@echo "Available targets:"
	@echo "  all        - Build the PDF (default)"
	@echo "  quick      - Quick build (single LaTeX pass)"
	@echo "  clean      - Remove auxiliary files"
	@echo "  distclean  - Remove all generated files including PDF"
	@echo "  view       - Build and view the PDF"
	@echo "  check-deps - Check if required tools are installed"
	@echo "  wordcount  - Count words in document (requires detex)"
	@echo "  help       - Show this help message"
	@echo ""
	@echo "Requirements:"
	@echo "  - pdflatex (from texlive-latex-base)"
	@echo "  - bibtex (from texlive-latex-base)"
	@echo "  - Standard LaTeX packages (from texlive-latex-extra)"

.PHONY: all quick clean distclean view check-deps wordcount help
