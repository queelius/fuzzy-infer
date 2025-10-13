# Documentation Deployment Guide

This guide explains how to build, preview, and deploy the FuzzyInfer documentation.

## Prerequisites

Install documentation dependencies:

```bash
pip install mkdocs-material mkdocstrings[python] mkdocs-jupyter mkdocs-git-revision-date-localized-plugin
```

Or install all dev dependencies:

```bash
pip install -e ".[dev]"
```

## Local Development

### Serve Documentation Locally

Start a local development server:

```bash
mkdocs serve
```

Then open http://localhost:8000 in your browser. The site will automatically reload when you save changes.

### Build Documentation

Build the static site:

```bash
mkdocs build
```

Output will be in the `site/` directory.

### Strict Build

Build with strict mode (fails on warnings):

```bash
mkdocs build --strict
```

Use this before committing to ensure all links and references are valid.

## Documentation Structure

```
docs/
├── index.md                    # Homepage
├── quick-start.md              # Quick start guide
├── installation.md             # Installation instructions
├── guide/                      # User guides
│   ├── concepts.md             # Core concepts
│   ├── inference.md            # How inference works
│   ├── fluent-api.md           # Fluent API guide
│   ├── cli.md                  # CLI usage
│   ├── unix-pipes.md           # Unix philosophy
│   ├── examples.md             # Code examples
│   └── notebook.ipynb          # Interactive tutorial
├── api/                        # API reference
│   ├── core.md                 # Core module
│   ├── models.md               # Data models
│   ├── fluent.md               # Fluent API
│   ├── jsonl.md                # JSONL serialization
│   └── cli.md                  # CLI module
├── development/                # Development docs
│   └── contributing.md         # Contributing guide
└── CHANGELOG.md                # Version history
```

## GitHub Pages Deployment

### Automatic Deployment

Documentation is automatically deployed to GitHub Pages when you push to `master` or `main` branch.

The workflow file is at `.github/workflows/docs.yml`.

### Manual Deployment

You can also deploy manually:

```bash
mkdocs gh-deploy
```

This builds the documentation and pushes it to the `gh-pages` branch.

## Configuration

Documentation is configured in `mkdocs.yml`:

### Key Settings

```yaml
site_name: FuzzyInfer
site_url: https://fuzzy-infer.readthedocs.io/

theme:
  name: material
  palette:
    - scheme: default
      primary: deep purple
      accent: amber

plugins:
  - search
  - mkdocstrings        # Auto-generate API docs from docstrings
  - mkdocs-jupyter      # Support Jupyter notebooks
  - git-revision-date   # Show last modified date

markdown_extensions:
  - admonition          # Call-out boxes
  - pymdownx.highlight  # Code highlighting
  - pymdownx.superfences # Code blocks
  - toc                 # Table of contents
```

## Writing Documentation

### Markdown Files

Documentation is written in Markdown with extensions:

#### Code Blocks

```python
from fuzzy_infer import FuzzyInfer, Fact

inf = FuzzyInfer()
inf.add_fact(Fact("is-bird", ["tweety"], 0.9))
```

#### Admonitions

```markdown
!!! note
    This is a note

!!! warning
    This is a warning

!!! tip
    This is a tip
```

#### Tabs

```markdown
=== "Python"
    ```python
    from fuzzy_infer import FuzzyInfer
    ```

=== "CLI"
    ```bash
    fuzzy-infer run rules.jsonl
    ```
```

### API Documentation

API docs are auto-generated from docstrings using mkdocstrings:

```markdown
# Core Module

::: fuzzy_infer.core.FuzzyInfer
    options:
      show_source: true
      members:
        - __init__
        - add_fact
        - run
```

This extracts docstrings from the Python code and renders them as documentation.

### Jupyter Notebooks

Notebooks are automatically rendered using mkdocs-jupyter:

1. Place notebook in `docs/guide/`
2. Add to navigation in `mkdocs.yml`
3. Notebook cells are executed and rendered

## Docstring Style

Use Google-style docstrings:

```python
def add_fact(self, fact: Fact) -> 'FuzzyInfer':
    """
    Add a fact to the knowledge base.

    Args:
        fact: The fact to add

    Returns:
        Self for method chaining

    Raises:
        FactValidationError: If fact is invalid

    Examples:
        >>> inf = FuzzyInfer()
        >>> inf.add_fact(Fact("is-bird", ["tweety"], 0.9))
    """
```

## Testing Documentation

### Check Links

```bash
# Build with strict mode
mkdocs build --strict

# Check for broken links
grep -r "]\(" docs/ | grep -v "http"
```

### Preview Changes

```bash
# Start local server
mkdocs serve

# Test on different port
mkdocs serve --dev-addr=localhost:8001
```

### Test in Docker

```bash
# Build in clean environment
docker run --rm -v $(pwd):/docs squidfunk/mkdocs-material build
```

## Common Issues

### "Module not found" errors

Ensure all dependencies are installed:

```bash
pip install -e ".[dev]"
```

### Docstring parsing errors

Check docstring format:
- Use Google-style docstrings
- Ensure proper indentation
- Close all code blocks

### Navigation issues

Check `mkdocs.yml` navigation structure:
- Files must exist
- Paths are relative to `docs/`
- Use proper YAML indentation

### Build warnings

Run strict build to catch issues:

```bash
mkdocs build --strict 2>&1 | less
```

## Updating Documentation

### Adding a New Page

1. Create Markdown file in `docs/`
2. Add to `mkdocs.yml` navigation
3. Test locally with `mkdocs serve`
4. Commit and push

### Adding a New API Reference

1. Ensure docstrings are complete in code
2. Create API page in `docs/api/`
3. Use mkdocstrings syntax
4. Add to navigation

### Adding Examples

1. Add example code to docstrings
2. Create example file in `examples/`
3. Reference in documentation
4. Test examples work

## Best Practices

### Writing Clear Documentation

- **Use examples**: Show, don't just tell
- **Be concise**: Get to the point quickly
- **Be practical**: Focus on real-world usage
- **Be consistent**: Use same terminology throughout
- **Be complete**: Cover all important features

### Maintaining Documentation

- Update docs with code changes
- Review docs in PRs
- Keep examples up to date
- Fix typos and errors promptly
- Archive outdated content

### Versioning Documentation

Use mike for versioned documentation:

```bash
# Deploy version
mike deploy 2.0 latest --update-aliases

# Set default version
mike set-default latest

# List versions
mike list
```

## Resources

- [MkDocs Documentation](https://www.mkdocs.org/)
- [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/)
- [mkdocstrings](https://mkdocstrings.github.io/)
- [Markdown Guide](https://www.markdownguide.org/)

## Support

For questions about documentation:
- Open an issue on GitHub
- Check existing documentation
- Review this deployment guide

## Summary

- Use `mkdocs serve` for local development
- Use `mkdocs build --strict` before committing
- Documentation auto-deploys on push to master
- Follow Google-style docstrings
- Keep examples practical and up-to-date

Happy documenting! 📚
