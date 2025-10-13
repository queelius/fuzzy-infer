#!/bin/bash
# Build script for FuzzyInfer technical report
# Alternative to Makefile for systems without make

set -e

MAIN="technical-report"
LATEX="pdflatex"
BIBTEX="bibtex"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

error() {
    echo -e "${RED}Error: $1${NC}" >&2
    exit 1
}

success() {
    echo -e "${GREEN}$1${NC}"
}

info() {
    echo -e "${YELLOW}$1${NC}"
}

# Check if pdflatex is installed
if ! command -v $LATEX &> /dev/null; then
    error "pdflatex not found. Please install TeX Live."
fi

if ! command -v $BIBTEX &> /dev/null; then
    error "bibtex not found. Please install TeX Live."
fi

# Parse command line arguments
QUICK=false
CLEAN=false
VIEW=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --quick|-q)
            QUICK=true
            shift
            ;;
        --clean|-c)
            CLEAN=true
            shift
            ;;
        --view|-v)
            VIEW=true
            shift
            ;;
        --help|-h)
            echo "FuzzyInfer Technical Report Build Script"
            echo ""
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --quick, -q    Quick build (single LaTeX pass)"
            echo "  --clean, -c    Clean auxiliary files before building"
            echo "  --view, -v     Open PDF after building"
            echo "  --help, -h     Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0              # Full build"
            echo "  $0 --quick      # Quick build"
            echo "  $0 --clean -v   # Clean, build, and view"
            exit 0
            ;;
        *)
            error "Unknown option: $1. Use --help for usage information."
            ;;
    esac
done

# Clean if requested
if [ "$CLEAN" = true ]; then
    info "Cleaning auxiliary files..."
    rm -f ${MAIN}.aux ${MAIN}.log ${MAIN}.bbl ${MAIN}.blg ${MAIN}.out ${MAIN}.toc
    success "Clean complete"
fi

# Build PDF
if [ "$QUICK" = true ]; then
    info "Quick build: running LaTeX once..."
    $LATEX -interaction=nonstopmode ${MAIN}.tex > /dev/null
    success "Quick build complete: ${MAIN}.pdf"
else
    info "Full build: running LaTeX passes..."

    # First pass
    info "  Pass 1/3..."
    $LATEX -interaction=nonstopmode ${MAIN}.tex > /dev/null || error "LaTeX pass 1 failed"

    # BibTeX (may fail if no citations, that's OK)
    info "  Running BibTeX..."
    $BIBTEX ${MAIN} > /dev/null 2>&1 || true

    # Second pass
    info "  Pass 2/3..."
    $LATEX -interaction=nonstopmode ${MAIN}.tex > /dev/null || error "LaTeX pass 2 failed"

    # Third pass
    info "  Pass 3/3..."
    $LATEX -interaction=nonstopmode ${MAIN}.tex > /dev/null || error "LaTeX pass 3 failed"

    success "Full build complete: ${MAIN}.pdf"
fi

# Show file info
if [ -f "${MAIN}.pdf" ]; then
    SIZE=$(du -h "${MAIN}.pdf" | cut -f1)
    PAGES=$(pdfinfo "${MAIN}.pdf" 2>/dev/null | grep "Pages:" | awk '{print $2}' || echo "?")
    info "  Size: ${SIZE}, Pages: ${PAGES}"
fi

# View if requested
if [ "$VIEW" = true ]; then
    info "Opening PDF..."
    if command -v xdg-open &> /dev/null; then
        xdg-open "${MAIN}.pdf" &
    elif command -v open &> /dev/null; then
        open "${MAIN}.pdf"
    elif command -v evince &> /dev/null; then
        evince "${MAIN}.pdf" &
    else
        error "No PDF viewer found. Please open ${MAIN}.pdf manually."
    fi
    success "PDF opened"
fi

exit 0
