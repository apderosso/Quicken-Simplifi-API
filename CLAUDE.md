# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an unofficial Python API wrapper for Quicken Simplifi that uses Playwright for browser automation. The project provides programmatic access to Simplifi account data, transactions, and other financial information through web scraping.

## Development Commands

### Setup
```bash
# Install package in editable mode
pip install -e .

# Install with development dependencies
pip install -e ".[dev]"

# Install with REST API support
pip install -e ".[api]"

# Install Playwright browsers (required)
playwright install chromium
```

### Testing
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_api.py

# Run single test function
pytest tests/test_api.py::test_function_name

# Run with coverage
pytest --cov=src/quicken_simplifi

# Integration tests (require credentials in .env)
python tests/test_with_2fa.py
python tests/test_complete_api.py
```

### Code Quality
```bash
# Format code
black src/ tests/

# Lint
flake8 src/ tests/ --max-line-length=100

# Type check
mypy src/
```

### Running the REST API
```bash
# Start FastAPI server
python -m quicken_simplifi.rest_api

# Or using uvicorn directly
uvicorn quicken_simplifi.rest_api:app --reload
```

## Architecture

### Browser Automation Flow

The API uses Playwright to automate Chrome/Chromium browsers. The login flow is critical:

1. **Login Page Navigation** - Navigate to `https://app.simplifimoney.com/login`
2. **Iframe Detection** - The actual login form is embedded in an iframe from `signin.quicken.com`
3. **Two-Step Authentication**:
   - Step 1: Enter email → click Continue
   - Step 2: Enter password → click Submit
   - Step 3 (if needed): Enter 2FA code → click Submit
4. **Frame Refresh** - The iframe may reload between steps, requiring re-detection

**Critical Implementation Detail**: Always search for frames by checking if `'signin.quicken.com'` is in `frame.url`. Do NOT use fixed frame indices as they can change.

### Data Extraction Strategy

Account and transaction data is extracted by:
1. Navigating to the dashboard (`https://simplifi.quicken.com/`)
2. Using `page.evaluate()` to run JavaScript that parses the page's `innerText`
3. Text parsing follows the hierarchical structure:
   - Account Groups (all caps: PERSONAL, BERAKAH GARDEN CO, etc.)
   - Categories (Banking, Credit, Savings, etc.)
   - Subcategories (Cash & Checking, Retirement, etc.)
   - Individual accounts (name + balance on next line)

**Why this approach**: The Simplifi UI is a React SPA with dynamically generated class names. Text-based parsing is more reliable than CSS selectors.

### Session Management

- The `SimplifiAPI` class manages a single Playwright browser instance
- Use as async context manager: `async with SimplifiAPI() as api:`
- Browser lifecycle: `start()` → operations → `close()`
- The REST API wrapper (`rest_api.py`) maintains a global `SessionManager` for persistent sessions

### Important URLs

- Login page: `https://app.simplifimoney.com/login`
- Actual domain after login: `https://simplifi.quicken.com/`
- Signin iframe: `https://signin.quicken.com/signin?...`

Note: The domain changes from `simplifimoney.com` to `quicken.com` after authentication.

## Testing Framework

The project uses pytest with pytest-asyncio and pytest-cov for comprehensive testing and coverage reporting.

### Test Structure

- `tests/test_api_unit.py` - Unit tests for extraction logic (no browser required)
- `tests/test_api_integration.py` - Integration tests with browser automation
- `tests/conftest.py` - Pytest fixtures and configuration
- `pytest.ini` - Pytest configuration

### Running Tests

```bash
# Install test dependencies
pip install -e ".[dev]"

# Unit tests only (fast, no authentication)
pytest tests/test_api_unit.py -v

# Integration tests (requires credentials + 2FA)
pytest tests/test_api_integration.py -v -s

# All tests
pytest tests/ -v

# With coverage report
pytest tests/test_api_unit.py --cov=src/quicken_simplifi --cov-report=html
```

See `tests/README.md` for detailed testing guide including test markers and troubleshooting.

### Integration Tests Require Credentials

Integration tests require real Simplifi credentials in a `.env` file:
```
SIMPLIFI_EMAIL=your-email@example.com
SIMPLIFI_PASSWORD=your-password
```

These tests will:
- Open a browser window (headless=False to allow 2FA interaction)
- Prompt for 2FA codes interactively in the terminal
- Test login, account extraction, transaction extraction, and screenshots

### Headless vs Headed Mode

- Use `headless=False` for integration tests and debugging to see browser actions
- Use `headless=True` (default) for automated unit testing
- Set `slow_mo` parameter to slow down actions for observation

## Known Issues & Workarounds

### Transaction Extraction from Dashboard

The `get_transactions()` method extracts transactions from the dashboard's "Recent Transactions" section by default (instead of navigating to a separate transactions page). This approach:
- Avoids navigation timeouts
- Is faster and more reliable
- Extracts transactions by parsing text in a 4-line pattern: Name, Category, Amount, Date
- Handles both expenses (e.g., `$45.96`) and refunds/income (e.g., `+$11.10`)
- Skips the summary line (e.g., "$4,096.17 spent from Tuesday - Today")

The extraction logic filters non-empty lines in the section and validates amounts and dates using regex patterns before returning transaction objects.

### 2FA on Every Login

Some Simplifi accounts require 2FA verification on every login attempt. The API handles this by:
- Detecting the presence of a code input field in the signin iframe
- Prompting the user for input if `two_factor_code` parameter not provided
- Accepting the code as a parameter for automated workflows

### Iframe Content Access

The login form content is in a cross-origin iframe, so:
- Cannot use `page.evaluate()` to access iframe DOM directly
- Must use Playwright's `frame` object and its methods (`fill()`, `click()`, etc.)
- Must wait for frame to load and selectors to appear before interacting

## CSV Conversion Utility

The `scripts/csv_to_simplifi.py` tool converts transaction CSVs to Simplifi's import format. It's a standalone script with its own CLI, not part of the main API package.

Default field mapping:
- Date → Date (converted to M/D/YYYY format)
- Payee → Description
- Amount → Consignor Amount (cleaned of $, commas, etc.)

## Code Style

- Line length: 100 characters (configured in pyproject.toml)
- Use async/await for all I/O operations
- Type hints required for public APIs
- Docstrings use Google style format
- Logging via `logging` module at INFO level
