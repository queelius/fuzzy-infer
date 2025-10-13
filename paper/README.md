# FuzzyInfer Technical Report

This directory contains the technical report for the FuzzyInfer project, a comprehensive academic paper describing the system's architecture, design, implementation, and evaluation.

## Contents

- **technical-report.tex** - Main LaTeX source file
- **Makefile** - Build automation
- **README.md** - This file

## Building the PDF

### Prerequisites

You need a LaTeX distribution installed. On most systems:

**Ubuntu/Debian:**
```bash
sudo apt-get install texlive-latex-base texlive-latex-extra texlive-fonts-recommended
```

**macOS (with Homebrew):**
```bash
brew install --cask mactex
# Or for a minimal installation:
brew install --cask basictex
```

**Fedora/RHEL:**
```bash
sudo dnf install texlive-scheme-basic texlive-collection-latexextra
```

**Windows:**
Download and install [MiKTeX](https://miktex.org/) or [TeX Live](https://www.tug.org/texlive/).

### Build Instructions

1. **Build the PDF:**
   ```bash
   make
   ```
   This runs pdflatex and bibtex multiple times to resolve all references and citations.

2. **Quick build (single pass):**
   ```bash
   make quick
   ```
   Faster but may have unresolved references.

3. **Build and view:**
   ```bash
   make view
   ```
   Builds the PDF and opens it in your default PDF viewer.

4. **Clean up auxiliary files:**
   ```bash
   make clean
   ```

5. **Remove all generated files:**
   ```bash
   make distclean
   ```

### Alternative: Build Script

If you prefer not to use Make, build directly with:

```bash
pdflatex technical-report.tex
bibtex technical-report
pdflatex technical-report.tex
pdflatex technical-report.tex
```

The multiple pdflatex runs are necessary to resolve cross-references and citations.

## Document Structure

The technical report is organized into the following sections:

1. **Abstract** - High-level summary of contributions
2. **Introduction** - Motivation and problem statement
3. **Background and Related Work** - Comparison with existing tools
4. **Architecture and Design** - System structure and data models
5. **API Design** - Fluent interfaces and CLI
6. **Implementation** - Key algorithms and design decisions
7. **Evaluation** - Test coverage, performance benchmarks, use cases
8. **Discussion** - Design tradeoffs and limitations
9. **Conclusion** - Summary and future work
10. **Appendices** - Installation guide and format specifications

## Key Features Documented

- Forward-chaining fuzzy inference engine
- Unix composability through JSONL streaming
- Fluent Pythonic API design
- Pattern matching with variables
- Test coverage (92%)
- Performance benchmarks (~1000 facts/second)
- Real-world use cases

## Document Statistics

- **Length**: Approximately 10-12 pages
- **Figures**: 1 architecture diagram
- **Tables**: 3 (coverage, performance, comparison)
- **Code Listings**: 10+ examples
- **References**: 9 citations

## Viewing the PDF

After building, the PDF will be available as `technical-report.pdf`. You can open it with any PDF viewer:

- **Linux**: evince, okular, xpdf
- **macOS**: Preview, Adobe Acrobat
- **Windows**: Adobe Acrobat, SumatraPDF

Or use the convenience target:
```bash
make view
```

## Citation Format

If you use this work, please cite:

```bibtex
@techreport{fuzzyinfer2025,
  title={FuzzyInfer: A Unix-Composable Fuzzy Logic Inference System with Pythonic API Design},
  author={FuzzyInfer Project Contributors},
  year={2025},
  institution={FuzzyInfer Project},
  url={https://github.com/queelius/fuzzy-infer}
}
```

## License

The technical report is released under the same MIT license as the FuzzyInfer project.

## Troubleshooting

**Problem: Missing LaTeX packages**

Solution: Install texlive-latex-extra:
```bash
sudo apt-get install texlive-latex-extra
```

**Problem: "Font not found" errors**

Solution: Install recommended fonts:
```bash
sudo apt-get install texlive-fonts-recommended texlive-fonts-extra
```

**Problem: Bibliography not appearing**

Solution: Make sure you run the full build sequence:
```bash
make distclean && make
```

**Problem: Undefined references**

Solution: Run pdflatex multiple times or use `make` which handles this automatically.

## Contributing

To improve the technical report:

1. Edit `technical-report.tex`
2. Test your changes: `make quick`
3. Do a full build: `make clean && make`
4. Submit a pull request

Please maintain:
- Academic tone and clarity
- Consistent formatting
- Accurate technical claims
- Proper citations

## Contact

For questions about the technical report:
- GitHub Issues: https://github.com/queelius/fuzzy-infer/issues
- Project Documentation: https://queelius.github.io/fuzzy-infer/

---

*FuzzyInfer Technical Report - Version 2.0.0 - October 2025*
