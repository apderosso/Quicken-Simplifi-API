# Contributing to Quicken Simplifi Python API

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to this project.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/yourusername/quicken-simplifi.git
   cd quicken-simplifi
   ```
3. **Set up development environment**:
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate

   # Install in development mode with dev dependencies
   pip install -e ".[dev]"

   # Install Playwright browsers
   playwright install chromium
   ```

## Development Workflow

### 1. Create a Branch

Create a new branch for your feature or bugfix:

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bugfix-name
```

### 2. Make Changes

- Write clear, documented code
- Follow the existing code style
- Add tests for new functionality
- Update documentation as needed

### 3. Test Your Changes

```bash
# Run tests
pytest tests/

# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type check (optional but recommended)
mypy src/
```

### 4. Commit Your Changes

Write clear, descriptive commit messages:

```bash
git add .
git commit -m "Add feature: description of your changes"
```

Follow these commit message guidelines:
- Use present tense ("Add feature" not "Added feature")
- Be descriptive but concise
- Reference issues if applicable (#123)

### 5. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a pull request on GitHub with:
- Clear title and description
- Reference to any related issues
- Screenshots/examples if applicable

## Code Style

### Python Style Guide

We follow PEP 8 with these specifics:
- Line length: 100 characters
- Use type hints where applicable
- Document functions with docstrings
- Use `async/await` for asynchronous code

Example:

```python
async def get_accounts(self) -> List[Dict[str, Any]]:
    """
    Get list of accounts from the dashboard.

    Returns:
        List of account dictionaries with name, balance, type, and group.
    """
    # Implementation
    pass
```

### Formatting

Use `black` for consistent formatting:

```bash
black src/ tests/ examples/
```

### Linting

Use `flake8` for code quality:

```bash
flake8 src/ tests/ --max-line-length=100
```

## Testing

### Writing Tests

- Place tests in the `tests/` directory
- Name test files as `test_*.py`
- Use descriptive test function names
- Include both unit and integration tests

Example:

```python
import pytest
from quicken_simplifi import SimplifiAPI

@pytest.mark.asyncio
async def test_login_success():
    """Test successful login."""
    api = SimplifiAPI()
    await api.start()

    result = await api.login("test@example.com", "password")

    assert result is True
    await api.close()
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_api.py

# Run with coverage
pytest --cov=src/quicken_simplifi --cov-report=html
```

## Documentation

### Docstrings

Use Google-style docstrings:

```python
def function_name(param1: str, param2: int) -> bool:
    """
    Brief description of function.

    More detailed description if needed.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ValueError: When something is wrong
    """
    pass
```

### README Updates

When adding features:
- Update the main README.md
- Add examples to the Quick Start section
- Update the API Reference if needed
- Add to the Roadmap or remove completed items

## Project Structure

```
quicken-simplifi/
├── src/quicken_simplifi/    # Main package
│   ├── __init__.py          # Package exports
│   ├── api.py               # Core API
│   └── rest_api.py          # REST API wrapper
├── tests/                    # Test files
├── examples/                 # Example scripts
├── scripts/                  # Utility scripts
├── docs/                     # Documentation
└── data/                     # Data files (gitignored)
```

## Adding New Features

### For API Methods

1. Add method to `src/quicken_simplifi/api.py`
2. Add docstring with description and examples
3. Export in `src/quicken_simplifi/__init__.py` if public
4. Add tests in `tests/test_api.py`
5. Update README with usage example
6. Create example in `examples/`

### For REST Endpoints

1. Add endpoint to `src/quicken_simplifi/rest_api.py`
2. Follow FastAPI conventions
3. Add request/response models
4. Update REST API documentation
5. Test with `curl` or Postman

## Common Tasks

### Adding Dependencies

1. Add to `requirements.txt`
2. Update `setup.py` and `pyproject.toml`
3. Document why the dependency is needed
4. Consider if it should be in `extras_require`

### Updating Documentation

1. Update relevant `.md` files in `docs/`
2. Update README.md if user-facing
3. Update docstrings in code
4. Regenerate API docs if applicable

## Code Review Process

Pull requests are reviewed based on:

1. **Code Quality**
   - Follows style guidelines
   - Well-documented
   - Includes tests
   - No unnecessary complexity

2. **Functionality**
   - Solves the stated problem
   - Doesn't break existing features
   - Handles edge cases

3. **Documentation**
   - README updated
   - Docstrings added
   - Examples provided

## Issue Reporting

When reporting issues:

1. **Search existing issues** first
2. **Provide details**:
   - Python version
   - Operating system
   - Full error message/traceback
   - Steps to reproduce
   - Expected vs actual behavior
3. **Include code samples** if applicable
4. **Add relevant labels** (bug, feature, documentation, etc.)

## Feature Requests

When requesting features:

1. **Check existing issues** and roadmap
2. **Describe the use case** clearly
3. **Explain why** it would be valuable
4. **Provide examples** of how it would work
5. **Consider contributing** the feature yourself

## Questions?

- Open a discussion on GitHub
- Check existing documentation
- Review example code
- Ask in pull request comments

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing to Quicken Simplifi Python API!
