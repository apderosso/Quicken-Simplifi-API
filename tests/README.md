# Testing Guide

This project uses pytest for testing with full coverage reporting.

## Test Structure

```
tests/
├── conftest.py                # Pytest fixtures and configuration
├── test_api_unit.py          # Unit tests (no browser required)
└── test_api_integration.py   # Integration tests (requires browser + auth)
```

## Running Tests

### Install Test Dependencies

```bash
pip install -e ".[dev]"
```

This installs:
- pytest
- pytest-asyncio
- pytest-cov
- Other dev tools (black, flake8, mypy)

### Run Unit Tests Only (Fast, No Auth Required)

```bash
pytest tests/test_api_unit.py -v
```

These tests use saved dashboard data and don't require authentication.

### Run Integration Tests (Requires Authentication)

```bash
pytest tests/test_api_integration.py -v -s
```

**Important Notes:**
- Integration tests open a browser window (headless=False)
- You will need to enter your 2FA code when prompted in the terminal
- Tests run sequentially, each requiring a new login
- Takes approximately 1-2 minutes per test

### Run All Tests

```bash
pytest tests/ -v
```

### Generate Coverage Report

```bash
# Terminal output with missing lines
pytest tests/test_api_unit.py -v --cov=src/quicken_simplifi --cov-report=term-missing

# HTML report (open htmlcov/index.html in browser)
pytest tests/test_api_unit.py -v --cov=src/quicken_simplifi --cov-report=html

# Both
pytest tests/test_api_unit.py -v --cov=src/quicken_simplifi --cov-report=term-missing --cov-report=html
```

## Test Markers

Tests are marked with pytest markers for selective running:

- `@pytest.mark.unit` - Unit tests (fast, no browser)
- `@pytest.mark.integration` - Integration tests (slow, requires browser)
- `@pytest.mark.slow` - Tests that take >10 seconds
- `@pytest.mark.requires_auth` - Tests that need Simplifi credentials

### Run Only Specific Test Types

```bash
# Only unit tests
pytest -m unit

# Only integration tests
pytest -m integration

# Everything except slow tests
pytest -m "not slow"
```

## Test Coverage

Current coverage (unit tests only):
- `__init__.py`: 100%
- `api.py`: ~27-41% (covers extraction logic, login, basic methods)
- `rest_api.py`: 0% (not tested yet)

Integration tests increase coverage to ~41% by testing:
- Login flow with 2FA
- Account extraction
- Transaction extraction
- Screenshot functionality

## Writing New Tests

### Unit Test Example

```python
import pytest

@pytest.mark.unit
def test_my_function():
    result = my_function()
    assert result == expected_value
```

### Integration Test Example

```python
import pytest

@pytest.mark.integration
@pytest.mark.requires_auth
@pytest.mark.slow
async def test_with_browser(authenticated_api):
    # authenticated_api fixture provides logged-in API instance
    result = await authenticated_api.some_method()
    assert result is not None
```

## Fixtures

Available fixtures (defined in `conftest.py`):

- `credentials` - Dict with email/password from .env
- `api_instance` - Unauthenticated SimplifiAPI instance
- `authenticated_api` - Logged-in SimplifiAPI instance (prompts for 2FA)
- `sample_dashboard_text` - Saved dashboard content for unit tests

## Troubleshooting

### "Missing SIMPLIFI_EMAIL or SIMPLIFI_PASSWORD"

Create a `.env` file in the project root:

```bash
SIMPLIFI_EMAIL=your@email.com
SIMPLIFI_PASSWORD=yourpassword
```

### Integration Tests Timeout

- Make sure you enter the 2FA code when prompted
- Check that your credentials in `.env` are correct
- Try running with `pytest -v -s` to see output

### Session/Browser Issues

If tests fail with browser errors, try:
1. Close any open Chrome/Chromium instances
2. Run tests one at a time: `pytest tests/test_api_integration.py::test_login -v`
3. Check that Playwright browsers are installed: `playwright install`

