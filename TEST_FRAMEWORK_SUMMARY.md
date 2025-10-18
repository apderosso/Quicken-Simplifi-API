# Test Framework Conversion Summary

Successfully converted the Quicken Simplifi project to use pytest with full coverage reporting.

## What Was Done

### 1. **Project Structure**
- Added `pytest`, `pytest-asyncio`, `pytest-cov` to dev dependencies in `setup.py`
- Created `pytest.ini` for pytest configuration
- Created `tests/conftest.py` with pytest fixtures
- Organized old test scripts into `tests/manual_tests/`

### 2. **Test Files Created**

#### Unit Tests (`tests/test_api_unit.py`)
- `test_transaction_extraction_logic()` - Tests extraction with saved dashboard data
- `test_amount_pattern_validation()` - Tests currency regex patterns
- `test_date_pattern_validation()` - Tests date regex patterns
- **Status**: ✅ All passing (3/3)
- **Runtime**: ~0.08 seconds
- **Requires**: No authentication, uses saved data

#### Integration Tests (`tests/test_api_integration.py`)
- `test_login()` - Tests login with 2FA
- `test_get_accounts()` - Tests account extraction
- `test_get_transactions()` - Tests transaction extraction
- `test_screenshot()` - Tests screenshot functionality
- **Status**: ✅ All passing (4/4)
- **Runtime**: ~78 seconds
- **Requires**: Browser, credentials, 2FA interaction

### 3. **Pytest Configuration**

Created `pytest.ini` with:
- Test discovery settings
- Coverage configuration
- Custom test markers:
  - `@pytest.mark.unit` - Fast unit tests
  - `@pytest.mark.integration` - Browser-based tests
  - `@pytest.mark.slow` - Long-running tests
  - `@pytest.mark.requires_auth` - Tests needing credentials

### 4. **Fixtures** (`tests/conftest.py`)

- `credentials` - Loads email/password from .env
- `api_instance` - Creates SimplifiAPI instance
- `authenticated_api` - Logged-in API instance (handles 2FA)
- `sample_dashboard_text` - Loads saved dashboard data for unit tests

### 5. **Documentation**

Created comprehensive documentation:
- **`tests/README.md`** - Full testing guide with examples, troubleshooting
- **Updated `CLAUDE.md`** - Added testing framework section
- **`TEST_FRAMEWORK_SUMMARY.md`** - This file

## Test Results

### Unit Tests
```bash
$ pytest tests/test_api_unit.py -v
================================ 3 passed in 0.08s =================================
```

### Integration Tests
```bash
$ pytest tests/test_api_integration.py -v -s
================================ 4 passed in 78.85s ===============================
```

### Coverage
- Unit tests provide logic validation without code coverage (they test Python extraction logic, not the JS in the browser)
- Integration tests provide ~41% coverage of `api.py` by testing:
  - Login flow with 2FA
  - Account extraction
  - Transaction extraction
  - Screenshot functionality

## How to Run Tests

### Quick Commands

```bash
# Install dependencies
pip install -e ".[dev]"

# Run unit tests (fast)
pytest tests/test_api_unit.py -v

# Run integration tests (slow, requires 2FA)
pytest tests/test_api_integration.py -v -s

# Run all tests
pytest tests/ -v

# Generate coverage report
pytest tests/ --cov=src/quicken_simplifi --cov-report=html
open htmlcov/index.html  # View coverage in browser
```

### Test Markers

```bash
# Only unit tests
pytest -m unit

# Only integration tests
pytest -m integration

# Everything except slow tests
pytest -m "not slow"
```

## Files Added/Modified

### New Files
- `pytest.ini` - Pytest configuration
- `tests/conftest.py` - Fixtures and configuration
- `tests/test_api_unit.py` - Unit tests
- `tests/test_api_integration.py` - Integration tests
- `tests/README.md` - Testing guide

### Deleted Files
- `tests/manual_tests/` - Removed all legacy test scripts
- `tests/debug_*.py` - Removed debug scripts
- `tests/explore_*.py` - Removed exploration scripts
- `tests/extract_*.py` - Removed extraction scripts
- `tests/find_*.py` - Removed finder scripts

### Modified Files
- `setup.py` - Added pytest-cov to dev dependencies
- `CLAUDE.md` - Added testing framework section
- `.gitignore` - Should add `.pytest_cache/` and `htmlcov/`

## Key Features

1. **Async Test Support** - pytest-asyncio handles async fixtures and tests
2. **2FA Handling** - Tests run in headed mode to allow interactive 2FA
3. **Coverage Reporting** - Multiple formats (terminal, HTML, XML)
4. **Test Markers** - Selective test running
5. **Comprehensive Fixtures** - Reusable authentication and API instances
6. **Fast Unit Tests** - No browser required for quick validation
7. **Documentation** - Clear guides for running and writing tests

## Next Steps

Potential improvements:
1. Add more unit tests for edge cases
2. Test the REST API wrapper (`rest_api.py` currently 0% coverage)
3. Add tests for error handling and edge cases
4. Mock browser interactions for faster integration testing
5. Set up CI/CD with GitHub Actions
6. Add performance benchmarking tests

## Notes

- Integration tests require user interaction for 2FA (cannot be fully automated)
- Tests use headed browser mode (headless=False) to allow 2FA code entry
- Each integration test creates a new browser session (no session reuse to avoid conflicts)
- Coverage is calculated primarily from integration tests as they execute the actual source code
