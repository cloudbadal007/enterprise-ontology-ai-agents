# Contributing to Enterprise Ontology-Powered AI Agents

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone <your-fork-url>`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Add tests for new features
6. Ensure all tests pass: `pytest`
7. Submit a pull request

## Code Style

- Follow PEP 8 style guidelines
- Use type hints for all functions
- Add docstrings (Google style) for all classes and methods
- Keep functions focused and small
- Add comments explaining WHY, not just WHAT

## Testing

- Write tests for all new features
- Ensure test coverage stays above 80%
- Run tests before submitting: `pytest`
- Include both unit tests and integration tests where appropriate

## Documentation

- Update README.md if adding new features
- Add docstrings to all new code
- Update relevant documentation in `docs/`
- Add examples if introducing new functionality

## Commit Messages

Use clear, descriptive commit messages:

```
feat: Add support for custom inference rules
fix: Correct SPARQL query syntax error
docs: Update ontology guide with new examples
test: Add tests for data bridge materialization
```

## Pull Request Process

1. Ensure all tests pass
2. Update documentation as needed
3. Add a clear description of changes
4. Reference any related issues
5. Request review from maintainers

## Areas for Contribution

- Additional inference rules
- Performance optimizations
- New SPARQL query patterns
- Documentation improvements
- Test coverage
- Example scripts
- Jupyter notebooks

## Questions?

Open an issue for discussion or questions about contributing.

Thank you for contributing! 🎉
