# Project Structure

This document describes the organization of the Quicken Simplifi Python API project.

## Directory Tree

```
quicken-simplifi/
├── .env                        # Environment variables (gitignored)
├── .gitignore                  # Git ignore rules
├── LICENSE                     # MIT License
├── README.md                   # Main project documentation
├── CONTRIBUTING.md             # Contribution guidelines
├── PROJECT_STRUCTURE.md        # This file
├── requirements.txt            # Python dependencies
├── setup.py                    # Package installation script
├── pyproject.toml              # Modern Python project configuration
│
├── src/                        # Source code
│   └── quicken_simplifi/
│       ├── __init__.py         # Package initialization
│       ├── api.py              # Main SimplifiAPI class
│       └── rest_api.py         # FastAPI REST interface
│
├── tests/                      # Test files
│   ├── __init__.py
│   ├── test_api.py             # Basic API tests
│   ├── test_with_2fa.py        # 2FA authentication test
│   ├── test_complete_api.py    # Complete integration test
│   ├── debug_login.py          # Debug utilities
│   ├── explore_authenticated.py
│   ├── extract_accounts_data.py
│   └── find_iframe.py
│
├── examples/                   # Usage examples
│   └── example_usage.py        # Basic usage examples
│
├── scripts/                    # Utility scripts
│   ├── csv_to_simplifi.py      # CSV conversion tool
│   └── convert_all.sh          # Batch conversion script
│
├── docs/                       # Documentation
│   ├── API_README.md           # API documentation
│   ├── API_TEST_RESULTS.md     # Test results and validation
│   └── CSV_CONVERSION.md       # CSV conversion guide
│
├── data/                       # Data files (gitignored)
│   ├── .gitkeep
│   ├── *.csv                   # Transaction CSV files
│   ├── *.json                  # Exported data
│   └── *.txt                   # Text data
│
└── screenshots/                # Screenshots (gitignored)
    ├── .gitkeep
    ├── *.png                   # Debug screenshots
    └── *.html                  # Saved HTML for debugging
```

## File Purposes

### Root Files

- **`.env`** - Environment variables (email, password)
- **`.gitignore`** - Specifies files Git should ignore
- **`LICENSE`** - MIT License for the project
- **`README.md`** - Main documentation and getting started guide
- **`CONTRIBUTING.md`** - Guidelines for contributors
- **`requirements.txt`** - Python package dependencies
- **`setup.py`** - Traditional package installation configuration
- **`pyproject.toml`** - Modern Python project configuration

### Source Code (`src/quicken_simplifi/`)

- **`__init__.py`** - Package initialization, exports SimplifiAPI
- **`api.py`** - Core API implementation
  - `SimplifiAPI` class
  - Login with 2FA support
  - Account data extraction
  - Transaction retrieval
  - Screenshot capture
- **`rest_api.py`** - FastAPI REST wrapper
  - REST endpoints
  - Session management
  - Request/response models

### Tests (`tests/`)

- **`test_api.py`** - Basic authentication test
- **`test_with_2fa.py`** - 2FA-enabled test
- **`test_complete_api.py`** - Full integration test
- **`debug_*.py`** - Debugging utilities
- **`explore_*.py`** - Exploration scripts
- **`extract_*.py`** - Data extraction scripts
- **`find_*.py`** - Element finding utilities

### Examples (`examples/`)

- **`example_usage.py`** - Demonstrates basic usage patterns

### Scripts (`scripts/`)

- **`csv_to_simplifi.py`** - Convert CSV files to Simplifi format
- **`convert_all.sh`** - Batch convert multiple CSV files

### Documentation (`docs/`)

- **`API_README.md`** - Detailed API documentation
- **`API_TEST_RESULTS.md`** - Test results and validation
- **`CSV_CONVERSION.md`** - CSV conversion guide

### Data (`data/`)

Contains user data files (all gitignored):
- Transaction CSVs (original and converted)
- Exported account data (JSON)
- Dashboard content snapshots (TXT)

### Screenshots (`screenshots/`)

Contains debugging screenshots (all gitignored):
- Login process screenshots
- Dashboard captures
- Error state captures
- Saved HTML pages

## Package Installation

### Development Installation

```bash
# Install in editable mode with all dependencies
pip install -e ".[dev]"

# Install Playwright browsers
playwright install chromium
```

### Production Installation

```bash
# Install package
pip install -e .

# Install Playwright browsers
playwright install chromium
```

### With Optional Features

```bash
# Install with REST API support
pip install -e ".[api]"

# Install with development tools
pip install -e ".[dev]"

# Install everything
pip install -e ".[api,dev]"
```

## Import Paths

After installation, import the package as:

```python
# Main API class
from quicken_simplifi import SimplifiAPI

# Use the API
async with SimplifiAPI() as api:
    await api.login(email, password)
    accounts = await api.get_accounts()
```

## Environment Variables

Create a `.env` file in the project root:

```bash
SIMPLIFI_EMAIL=your-email@example.com
SIMPLIFI_PASSWORD=your-password
PORT=8000  # Optional, for REST API
```

## Git Workflow

```bash
# Clone repository
git clone https://github.com/yourusername/quicken-simplifi.git
cd quicken-simplifi

# Create feature branch
git checkout -b feature/my-feature

# Make changes, commit
git add .
git commit -m "Add my feature"

# Push and create PR
git push origin feature/my-feature
```

## Testing Workflow

```bash
# Run all tests
pytest

# Run specific test
pytest tests/test_api.py

# Run with coverage
pytest --cov=src/quicken_simplifi

# Run integration tests (requires credentials)
python tests/test_complete_api.py
```

## Building Distribution

```bash
# Build package
python -m build

# Install locally
pip install dist/quicken_simplifi-0.1.0-py3-none-any.whl

# Upload to PyPI (when ready)
python -m twine upload dist/*
```

## Project Evolution

### Version 0.1.0 (Current)
- ✅ Basic authentication
- ✅ 2FA support
- ✅ Account data extraction
- ✅ Transaction retrieval
- ✅ CSV conversion tool
- ✅ REST API wrapper
- ✅ Comprehensive documentation

### Future Versions
- [ ] CLI tool
- [ ] Session persistence
- [ ] Enhanced transaction filtering
- [ ] Budget/spending plan data
- [ ] Bill tracking
- [ ] Investment tracking
- [ ] Export to multiple formats
