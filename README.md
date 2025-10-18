# Quicken Simplifi Python API

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An unofficial Python API wrapper for Quicken Simplifi using browser automation. This library allows you to programmatically access your Simplifi account data, including accounts, transactions, and more.

## Features

- ✅ **Authentication** - Login with email/password and 2FA support
- ✅ **Account Data** - Retrieve all accounts with balances, categories, and groups
- ✅ **Transactions** - Access transaction history
- ✅ **REST API** - Optional FastAPI REST interface
- ✅ **CSV Conversion** - Convert transaction CSVs to Simplifi format

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/quicken-simplifi.git
cd quicken-simplifi

# Install dependencies
pip install -e .

# Install Playwright browsers
playwright install chromium
```

### Basic Usage

```python
import asyncio
from quicken_simplifi import SimplifiAPI

async def main():
    async with SimplifiAPI(headless=False) as api:
        # Login (will prompt for 2FA code if required)
        if await api.login("your-email@example.com", "your-password"):
            # Get all accounts
            accounts = await api.get_accounts()
            print(f"Found {len(accounts)} accounts")

            for account in accounts:
                print(f"{account['name']}: {account['balance']}")

            # Get recent transactions
            transactions = await api.get_transactions(limit=10)
            for trans in transactions:
                print(f"{trans['name']}: {trans['amount']} on {trans['date']}")

asyncio.run(main())
```

### Environment Variables

Create a `.env` file in the project root:

```bash
SIMPLIFI_EMAIL=your-email@example.com
SIMPLIFI_PASSWORD=your-password
```

## Project Structure

```
quicken-simplifi/
├── src/
│   └── quicken_simplifi/
│       ├── __init__.py         # Package initialization
│       ├── api.py              # Main SimplifiAPI class
│       └── rest_api.py         # FastAPI REST interface
├── tests/
│   ├── test_api.py             # API tests
│   ├── test_with_2fa.py        # 2FA authentication test
│   └── test_complete_api.py    # Complete integration test
├── examples/
│   └── example_usage.py        # Usage examples
├── scripts/
│   ├── csv_to_simplifi.py      # CSV conversion utility
│   └── convert_all.sh          # Batch conversion script
├── data/                       # Data files (gitignored)
├── docs/                       # Documentation
├── screenshots/                # Debug screenshots (gitignored)
├── .env                        # Environment variables (gitignored)
├── requirements.txt            # Python dependencies
├── setup.py                    # Package setup
├── pyproject.toml              # Modern Python project config
└── README.md                   # This file
```

## API Reference

### SimplifiAPI

Main class for interacting with Quicken Simplifi.

#### Methods

**`__init__(headless=True, slow_mo=100)`**
- `headless`: Run browser in headless mode (default: True)
- `slow_mo`: Slow down operations by milliseconds (default: 100)

**`async login(email, password, two_factor_code=None)`**
- Login to Quicken Simplifi
- Automatically handles 2FA if required
- Returns: `bool` - True if login successful

**`async get_accounts()`**
- Retrieve all accounts with details
- Returns: `List[Dict]` with keys:
  - `name`: Account name
  - `balance`: Current balance
  - `group`: Account group (e.g., "PERSONAL", "BUSINESS")
  - `category`: Account category (e.g., "Banking", "Credit")
  - `subcategory`: Account subcategory

**`async get_transactions(account_name=None, limit=100)`**
- Get recent transactions
- `account_name`: Optional filter by account
- `limit`: Maximum number of transactions (default: 100)
- Returns: `List[Dict]` with keys:
  - `name`: Transaction name/payee
  - `category`: Transaction category
  - `amount`: Transaction amount
  - `date`: Transaction date

**`async screenshot(filename)`**
- Capture screenshot of current page
- Useful for debugging

## Testing

Run the complete test suite:

```bash
# Basic API test
python tests/test_api.py

# Test with 2FA
python tests/test_with_2fa.py

# Complete integration test
python tests/test_complete_api.py
```

## CSV Conversion Tool

Convert transaction CSVs to Simplifi import format:

```bash
# Basic conversion
python scripts/csv_to_simplifi.py input.csv

# With tags
python scripts/csv_to_simplifi.py input.csv -t "Store Name" -t "Category"

# Custom field mapping
python scripts/csv_to_simplifi.py input.csv \
  -d "Transaction Date" \
  -p "Vendor Name" \
  -a "Net Amount"
```

See [CSV Conversion Guide](docs/CSV_CONVERSION.md) for more details.

## REST API (Optional)

Start the FastAPI REST server:

```bash
# Install API dependencies
pip install -e ".[api]"

# Start server
python -m quicken_simplifi.rest_api
```

API will be available at http://localhost:8000

Endpoints:
- `POST /auth/login` - Login
- `POST /auth/logout` - Logout
- `GET /accounts` - Get all accounts
- `GET /accounts/{account_name}/transactions` - Get transactions
- `POST /transactions/import` - Import transactions from CSV

Visit http://localhost:8000/docs for interactive API documentation.

## Development

### Setup Development Environment

```bash
# Install with development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

## Documentation

- [API Documentation](docs/API_README.md)
- [Test Results](docs/API_TEST_RESULTS.md)
- [CSV Conversion Guide](docs/CSV_CONVERSION.md)

## Known Issues

1. **Transactions Navigation Timeout**: Occasional timeout when navigating to transactions page
   - **Workaround**: Transactions visible on dashboard can be extracted

2. **2FA Required**: Some accounts require 2FA on every login
   - **Workaround**: Run in non-headless mode and enter code when prompted

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Disclaimer

This is an **unofficial** API wrapper and is not affiliated with, endorsed by, or connected to Quicken Inc. or Quicken Simplifi. Use at your own risk.

**Important Security Notes**:
- Store credentials securely (use `.env` file, never commit)
- This tool uses browser automation and requires your login credentials
- Use responsibly and respect Quicken's terms of service

## License

MIT License - see LICENSE file for details

## Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check existing documentation in `docs/`
- Review example code in `examples/`

## Roadmap

- [ ] Improve transaction extraction reliability
- [ ] Add support for bill tracking
- [ ] Implement spending plan data extraction
- [ ] Add export to multiple formats (CSV, Excel, JSON)
- [ ] Create CLI tool for common operations
- [ ] Add session persistence/caching
- [ ] Implement rate limiting
- [ ] Add more comprehensive tests

## Acknowledgments

Built with:
- [Playwright](https://playwright.dev/) - Browser automation
- [FastAPI](https://fastapi.tiangolo.com/) - REST API framework
- [Pydantic](https://pydantic-docs.helpmanual.io/) - Data validation
