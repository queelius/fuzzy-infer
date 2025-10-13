# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2024-01-25

### Added
- Initial release of FuzzyInfer
- Core fuzzy inference engine with forward-chaining
- Dataclass-based models for Facts, Rules, Conditions, and Actions
- Fluent/chainable API for intuitive usage
- Context manager support for inference sessions
- RuleBuilder pattern for easy rule construction
- Comprehensive type hints throughout the codebase
- Fuzzy logic operations (min/max, product, Łukasiewicz norms)
- Multiple membership functions (triangular, trapezoidal, Gaussian, sigmoid, bell)
- JSON/YAML serialization support
- Command-line interface with interactive mode
- Property-based testing with Hypothesis
- 90%+ test coverage with unit and integration tests
- GitHub Actions CI/CD pipeline
- Pre-commit hooks for code quality
- Comprehensive documentation and examples

### Features
- **Fuzzy Logic Support**: Handle uncertainty with degrees of belief (0.0 to 1.0)
- **Forward Chaining**: Efficient inference using production rules
- **Variable Binding**: Support for variables in rules (e.g., ?x, ?y)
- **Logical Operators**: AND, OR, NOT conditions in rules
- **Degree Constraints**: Rules can specify minimum degree thresholds
- **Degree Calculations**: Support for arithmetic operations on degrees
- **Rule Priorities**: Control rule execution order
- **Fuzzy OR**: Automatic combination of facts using maximum degree
- **Extensible Architecture**: Easy to add new features and operations

### Developer Experience
- Modern Python packaging with pyproject.toml
- Makefile for common development tasks
- Black for code formatting
- Ruff for fast linting
- MyPy for type checking
- Pytest for testing
- Rich CLI with colorful output
- Logging support with configurable levels

### Documentation
- Comprehensive README with examples
- API documentation with docstrings
- Usage guide and tutorials
- CLAUDE.md for AI-assisted development

### Known Limitations
- Brute-force forward chaining (not optimized like Rete algorithm)
- Designed for educational purposes and prototyping
- No backward chaining support yet
- No built-in persistence beyond JSON/YAML

## [Unreleased]

### Planned
- LLM integration for dynamic rule generation
- Performance optimizations
- Backward chaining support
- Web-based visualization interface
- Additional defuzzification methods
- Parallel inference execution
- Rule learning from examples

---

For more information, see the [README](README.md) and [documentation](docs/).