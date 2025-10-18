# Quicken Simplifi API Wrapper

Unofficial API wrapper for Quicken Simplifi using browser automation (Playwright). This allows you to programmatically interact with Quicken Simplifi's web interface.

## Features

- **Browser Automation**: Uses Playwright to control a real browser
- **Headless or Visible Mode**: Run in background or watch it work
- **Session Management**: Handles login and authentication
- **Transaction Import**: Programmatically import CSV files
- **REST API Server**: Optional FastAPI server for HTTP access
- **Account Access**: Fetch account and transaction data

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

Install Playwright browsers:

```bash
playwright install chromium
```

## Quick Start

### Python API Usage

```python
import asyncio
from simplifi_api import SimplifiAPI

async def main():
    # Create API instance
    async with SimplifiAPI(headless=True) as api:
        # Login
        await api.login("your-email@example.com", "your-password")

        # Import transactions
        await api.import_transactions(
            account_name="My Account",
            csv_file_path="transactions_simplifi.csv"
        )

asyncio.run(main())
```

### Environment Variables

Set credentials as environment variables:

```bash
export SIMPLIFI_EMAIL="your-email@example.com"
export SIMPLIFI_PASSWORD="your-password"
```

### Run Examples

```bash
python3 example_usage.py
```

## REST API Server

Start the REST API server:

```bash
python3 simplifi_rest_api.py
```

Or using uvicorn:

```bash
uvicorn simplifi_rest_api:app --reload
```

The API will be available at `http://localhost:8000` with interactive docs at `http://localhost:8000/docs`.

### REST API Endpoints

**Authentication:**
```bash
# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'

# Logout
curl -X POST http://localhost:8000/auth/logout
```

**Import Transactions:**
```bash
curl -X POST http://localhost:8000/transactions/import \
  -F "account_name=My Account" \
  -F "file=@5th_ave_simplifi.csv"
```

**Get Accounts:**
```bash
curl http://localhost:8000/accounts
```

**Get Transactions:**
```bash
curl http://localhost:8000/accounts/My%20Account/transactions?limit=50
```

**Health Check:**
```bash
curl http://localhost:8000/health
```

## Python API Reference

### SimplifiAPI Class

#### Constructor

```python
SimplifiAPI(headless=True, slow_mo=100)
```

Parameters:
- `headless` (bool): Run browser in headless mode (default: True)
- `slow_mo` (int): Slow down operations by milliseconds (default: 100)

#### Methods

**start()**
Start the browser instance.

**close()**
Close the browser and cleanup resources.

**login(email: str, password: str) -> bool**
Login to Quicken Simplifi.

Returns: True if successful, False otherwise.

**import_transactions(account_name: str, csv_file_path: str) -> bool**
Import transactions from a CSV file.

Parameters:
- `account_name`: Name of the account to import into
- `csv_file_path`: Path to Simplifi-formatted CSV file

Returns: True if successful, False otherwise.

**navigate_to_account(account_name: str) -> bool**
Navigate to a specific account's transaction page.

**get_accounts() -> List[Dict]**
Get list of accounts (implementation depends on page structure).

**get_transactions(account_name: str, limit: int) -> List[Dict]**
Get recent transactions from an account.

**screenshot(filename: str)**
Take a screenshot of the current page.

## Complete Workflow Example

```python
#!/usr/bin/env python3
import asyncio
import os
from simplifi_api import SimplifiAPI

async def import_all_stores():
    """Import transactions from all store CSV files."""

    email = os.getenv('SIMPLIFI_EMAIL')
    password = os.getenv('SIMPLIFI_PASSWORD')

    # Account name in Simplifi where transactions should be imported
    account_name = "Business Income"

    # Files to import
    files = [
        ("5th ave_simplifi.csv", "5th Ave"),
        ("phoenix_simplifi.csv", "Phoenix"),
        ("scottsdale_simplifi.csv", "Scottsdale"),
    ]

    # Use visible browser to see what's happening
    async with SimplifiAPI(headless=False, slow_mo=500) as api:
        # Login
        print(f"Logging in as {email}...")
        if not await api.login(email, password):
            print("Login failed!")
            return

        print("Login successful!\n")

        # Import each file
        for csv_file, store_name in files:
            print(f"Importing {store_name} transactions...")

            success = await api.import_transactions(account_name, csv_file)

            if success:
                print(f"✓ {store_name} imported successfully\n")
            else:
                print(f"✗ {store_name} import failed\n")

            # Wait between imports
            await asyncio.sleep(2)

        print("All imports complete!")

        # Take a final screenshot
        await api.screenshot("final_result.png")
        print("Screenshot saved: final_result.png")

if __name__ == '__main__':
    asyncio.run(import_all_stores())
```

## Automated Scheduled Imports

You can use cron (Linux/Mac) or Task Scheduler (Windows) to automatically import transactions on a schedule.

### Example Cron Job

```bash
# Run every day at 8 AM
0 8 * * * cd /path/to/quicken && python3 import_all_stores.py >> /var/log/simplifi_import.log 2>&1
```

## Integration with CSV Converter

Combine with the CSV converter for a complete pipeline:

```python
#!/usr/bin/env python3
"""Complete pipeline: Convert CSV -> Import to Simplifi"""

import asyncio
import sys
from pathlib import Path
from csv_to_simplifi import SimplifiConverter
from simplifi_api import SimplifiAPI

async def convert_and_import(source_csv: str, account_name: str, tags: list):
    """Convert a CSV file and import it to Simplifi."""

    # Step 1: Convert to Simplifi format
    print(f"Converting {source_csv}...")
    config = {
        'date_field': 'Date',
        'payee_field': 'Description',
        'amount_field': 'Consignor Amount',
        'tags': tags
    }

    converter = SimplifiConverter(config)
    output_file = converter.convert_file(source_csv)
    print(f"✓ Converted to {output_file}\n")

    # Step 2: Import to Simplifi
    email = os.getenv('SIMPLIFI_EMAIL')
    password = os.getenv('SIMPLIFI_PASSWORD')

    async with SimplifiAPI(headless=True) as api:
        print("Logging in to Simplifi...")
        if not await api.login(email, password):
            print("Login failed!")
            return False

        print(f"Importing to {account_name}...")
        success = await api.import_transactions(account_name, str(output_file))

        if success:
            print("✓ Import successful!")
            return True
        else:
            print("✗ Import failed!")
            return False

if __name__ == '__main__':
    # Example: Process all store files
    asyncio.run(convert_and_import(
        source_csv="5th ave.csv",
        account_name="Business Income",
        tags=["5th Ave Store", "Consignment"]
    ))
```

## Troubleshooting

### Selectors Not Working

The web selectors in the code may need to be updated if Quicken Simplifi changes their website. To debug:

1. Run with `headless=False` to see the browser
2. Use `slow_mo=2000` to slow down operations
3. Take screenshots to see where it fails
4. Inspect the page and update selectors in `simplifi_api.py`

### Login Issues

- Verify credentials are correct
- Check if 2FA is enabled (not currently supported)
- Ensure account is not locked

### Import Button Not Found

The import button selector may need adjustment. Inspect the Simplifi web interface and update the selector in the `import_transactions` method:

```python
# In simplifi_api.py, line ~XXX
import_button = await self.page.query_selector('YOUR_UPDATED_SELECTOR')
```

### Debugging with Browser Developer Tools

Run in visible mode and use Playwright's built-in debugging:

```bash
PWDEBUG=1 python3 example_usage.py
```

## Security Notes

- Store credentials securely (use environment variables, not hardcoded)
- Run in headless mode in production
- Be cautious with browser automation on financial sites
- This is an unofficial tool - use at your own risk
- Consider using session persistence to reduce logins

## Limitations

- **No Official API**: This uses browser automation, which is fragile
- **No 2FA Support**: Two-factor authentication is not currently supported
- **Rate Limiting**: Too many rapid operations may trigger security measures
- **Page Changes**: Quicken may update their site, breaking selectors
- **Read-Only Recommended**: Primarily designed for importing transactions

## Future Enhancements

Potential improvements:
- [ ] Session persistence (cookies/local storage)
- [ ] Support for 2FA via TOTP
- [ ] More robust selector strategies
- [ ] Transaction categorization
- [ ] Budget manipulation
- [ ] Account creation/modification
- [ ] Webhook support for automated imports

## License

Free to use and modify. No warranty provided. Use at your own risk.

## Disclaimer

This is an unofficial tool not affiliated with or endorsed by Quicken Inc. Use responsibly and in accordance with Quicken Simplifi's terms of service.
