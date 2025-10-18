#!/usr/bin/env python3
"""
Quicken Simplifi API Wrapper using Playwright for browser automation.

This module provides a programmatic interface to Quicken Simplifi's web application,
allowing you to automate tasks like importing transactions, fetching account data, etc.
"""

import asyncio
import os
from pathlib import Path
from typing import Optional, List, Dict, Any
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SimplifiAPI:
    """
    API wrapper for Quicken Simplifi using browser automation.

    This class provides methods to interact with Quicken Simplifi programmatically
    by controlling a headless (or headed) browser.
    """

    BASE_URL = "https://app.simplifimoney.com"
    LOGIN_URL = "https://app.simplifimoney.com/login"

    def __init__(self, headless: bool = True, slow_mo: int = 100):
        """
        Initialize the Simplifi API wrapper.

        Args:
            headless: Run browser in headless mode (default: True)
            slow_mo: Slow down operations by specified milliseconds (default: 100)
        """
        self.headless = headless
        self.slow_mo = slow_mo
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self._playwright = None

    async def __aenter__(self):
        """Context manager entry."""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        await self.close()

    async def start(self):
        """Start the browser and create a new page."""
        logger.info("Starting browser...")
        self._playwright = await async_playwright().start()

        self.browser = await self._playwright.chromium.launch(
            headless=self.headless,
            slow_mo=self.slow_mo
        )

        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        )

        self.page = await self.context.new_page()
        logger.info("Browser started successfully")

    async def close(self):
        """Close the browser and cleanup resources."""
        logger.info("Closing browser...")
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self._playwright:
            await self._playwright.stop()
        logger.info("Browser closed")

    async def _get_signin_frame(self) -> Optional[Any]:
        """
        Get the signin.quicken.com iframe.

        Returns:
            Frame object if found, None otherwise
        """
        for frame in self.page.frames:
            if 'signin.quicken.com' in frame.url:
                return frame
        return None

    async def login(self, email: str, password: str, two_factor_code: Optional[str] = None) -> bool:
        """
        Login to Quicken Simplifi.

        Args:
            email: User email
            password: User password
            two_factor_code: Optional 2FA code. If not provided and 2FA is required, will prompt user.

        Returns:
            True if login successful, False otherwise
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")

        logger.info(f"Logging in as {email}...")

        try:
            # Navigate to login page
            await self.page.goto(self.LOGIN_URL, wait_until='networkidle')

            # Wait for iframe to load and get it
            await asyncio.sleep(1)  # Brief wait for iframe to initialize
            signin_frame = await self._get_signin_frame()

            if not signin_frame:
                logger.error("Could not find signin iframe")
                return False

            logger.info(f"Found signin iframe: {signin_frame.url}")

            # Step 1: Enter email
            # Wait for email input to be ready and visible
            email_input = await signin_frame.wait_for_selector(
                'input[name="username"]',
                state='visible',
                timeout=10000
            )

            # Type email as soon as field is ready
            await email_input.fill(email)
            logger.info("Email entered")

            # Wait for and click the continue button
            continue_button = await signin_frame.wait_for_selector(
                'button[type="submit"]',
                state='visible',
                timeout=5000
            )
            await continue_button.click()
            logger.info("Clicked Continue button")

            # Step 2: Enter password
            # Wait for password field to appear (indicates email was accepted)
            signin_frame = await self._get_signin_frame()
            if not signin_frame:
                logger.error("Lost signin iframe after email submission")
                return False

            password_input = await signin_frame.wait_for_selector(
                'input[type="password"]',
                state='visible',
                timeout=10000
            )

            # Type password as soon as field is ready
            await password_input.fill(password)
            logger.info("Password entered")

            # Wait for and click submit button
            submit_button = await signin_frame.wait_for_selector(
                'button[type="submit"]',
                state='visible',
                timeout=5000
            )
            await submit_button.click()
            logger.info("Clicked submit button")

            # Wait for navigation or 2FA prompt
            await asyncio.sleep(2)

            # Step 3: Check if 2FA is required
            signin_frame = await self._get_signin_frame()

            if signin_frame:
                # Check if there's a 2FA code input by waiting briefly
                try:
                    code_input = await signin_frame.wait_for_selector(
                        'input[type="text"]',
                        state='visible',
                        timeout=3000
                    )

                    if code_input:
                        logger.info("2FA verification required")

                        # Get the 2FA code
                        code = two_factor_code
                        if not code:
                            # Prompt user for code if not provided
                            logger.info("2FA code not provided, prompting user...")
                            print("\n" + "="*60)
                            print("2FA VERIFICATION REQUIRED")
                            print("="*60)
                            print("A verification code has been sent to your phone.")
                            code = input("Enter the 6-digit code: ").strip()

                        # Enter the 2FA code as soon as possible
                        await code_input.fill(code)
                        logger.info("2FA code entered")

                        # Submit the code
                        submit_button = await signin_frame.wait_for_selector(
                            'button[type="submit"]',
                            state='visible',
                            timeout=5000
                        )
                        await submit_button.click()
                        logger.info("Clicked submit button for 2FA")

                        # Wait for dashboard to load
                        await self.page.wait_for_url(
                            lambda url: 'app.simplifimoney.com' in url or 'login' not in url.lower(),
                            timeout=10000
                        )

                except Exception as e:
                    logger.info(f"No 2FA required or already redirected: {e}")

            # Verify login success by checking URL
            current_url = self.page.url

            if 'app.simplifimoney.com' in current_url or 'login' not in current_url.lower():
                logger.info(f"Login successful - current URL: {current_url}")
                return True
            else:
                logger.error(f"Login may have failed - current URL: {current_url}")
                return False

        except Exception as e:
            logger.error(f"Login failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return False

    async def navigate_to_account(self, account_name: str) -> bool:
        """
        Navigate to a specific account.

        Args:
            account_name: Name of the account to navigate to

        Returns:
            True if successful, False otherwise
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")

        logger.info(f"Navigating to account: {account_name}")

        try:
            # Click on Transactions in the left menu
            transactions_link = await self.page.query_selector(
                'a:has-text("Transactions"), button:has-text("Transactions")'
            )

            if transactions_link:
                await transactions_link.click()
                await self.page.wait_for_load_state('networkidle')

            # Find and click on the specific account
            account_link = await self.page.query_selector(f'text="{account_name}"')

            if account_link:
                await account_link.click()
                await self.page.wait_for_load_state('networkidle')
                logger.info(f"Navigated to account: {account_name}")
                return True
            else:
                logger.error(f"Account not found: {account_name}")
                return False

        except Exception as e:
            logger.error(f"Failed to navigate to account: {e}")
            return False

    async def import_transactions(self, account_name: str, csv_file_path: str) -> bool:
        """
        Import transactions from a CSV file into a specific account.

        Args:
            account_name: Name of the account to import into
            csv_file_path: Path to the CSV file to import

        Returns:
            True if successful, False otherwise
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")

        csv_path = Path(csv_file_path).resolve()
        if not csv_path.exists():
            logger.error(f"CSV file not found: {csv_file_path}")
            return False

        logger.info(f"Importing transactions from {csv_file_path} to {account_name}")

        try:
            # Navigate to the account
            if not await self.navigate_to_account(account_name):
                return False

            # Click the import button (cloud with upward arrow icon)
            # This selector may need adjustment based on actual page structure
            import_button = await self.page.query_selector(
                'button[aria-label*="import"], button[title*="import"], [data-testid*="import"]'
            )

            if not import_button:
                # Try alternative selectors
                import_button = await self.page.query_selector('button:has-text("Import")')

            if import_button:
                await import_button.click()
                await asyncio.sleep(1)
            else:
                logger.error("Import button not found")
                return False

            # Select "Custom CSV" or similar option
            custom_csv_option = await self.page.query_selector(
                'text="Custom", text="Custom CSV", text="Upload CSV"'
            )

            if custom_csv_option:
                await custom_csv_option.click()
                await asyncio.sleep(1)

            # Upload the file
            file_input = await self.page.query_selector('input[type="file"]')

            if file_input:
                await file_input.set_input_files(str(csv_path))
                logger.info(f"File uploaded: {csv_path}")
                await asyncio.sleep(2)
            else:
                logger.error("File input not found")
                return False

            # Look for and click the final import/confirm button
            confirm_button = await self.page.query_selector(
                'button:has-text("Import"), button:has-text("Continue"), button:has-text("Confirm")'
            )

            if confirm_button:
                await confirm_button.click()
                await self.page.wait_for_load_state('networkidle')
                logger.info("Transactions imported successfully")
                return True
            else:
                logger.warning("Confirm button not found - file may have been uploaded")
                return True

        except Exception as e:
            logger.error(f"Failed to import transactions: {e}")
            return False

    async def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Get list of accounts from the dashboard.

        Returns:
            List of account dictionaries with name, balance, type, and group.
            Structure: [{
                'name': str,
                'balance': str,
                'group': str,  # e.g., 'BERAKAH GARDEN CO', 'PAL TECHNOLOGIES', 'PERSONAL'
                'category': str,  # e.g., 'Banking', 'Credit', 'Savings', 'Investments'
                'subcategory': str  # e.g., 'Cash & Checking', 'Retirement'
            }, ...]
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")

        logger.info("Fetching accounts...")

        try:
            # Make sure we're on the dashboard where accounts are visible
            current_url = self.page.url
            if 'simplifi.quicken.com' not in current_url:
                await self.page.goto("https://simplifi.quicken.com/", wait_until='networkidle')
                await asyncio.sleep(3)

            # Extract account information from the sidebar
            accounts_data = await self.page.evaluate('''() => {
                const accounts = [];
                const pageText = document.body.innerText;
                const lines = pageText.split('\\n');

                let currentGroup = null;
                let currentCategory = null;
                let currentSubcategory = null;
                let netWorth = null;

                // Parse the hierarchical account structure
                for (let i = 0; i < lines.length; i++) {
                    const line = lines[i].trim();
                    const nextLine = i + 1 < lines.length ? lines[i + 1].trim() : '';

                    // Skip empty lines
                    if (!line) continue;

                    // Get Net Worth
                    if (line === 'Net Worth' && nextLine.match(/^[-$0-9,\\.]+$/)) {
                        netWorth = nextLine;
                        continue;
                    }

                    // Check if this is a top-level group (all caps, followed by a balance)
                    if (line === line.toUpperCase() &&
                        line.length > 3 &&
                        nextLine.match(/^-?\\$[0-9,]+\\.[0-9]{2}$/)) {
                        currentGroup = line;
                        currentCategory = null;
                        currentSubcategory = null;
                        continue;
                    }

                    // Check if this is a category (Banking, Credit, Savings, etc.)
                    if (['Banking', 'Credit', 'Savings', 'Investments', 'Business Payments',
                         'Assets', 'Liabilities', 'Real Estate', 'Home Loan', 'Personal Loan',
                         'Brokerage', 'Retirement'].includes(line) &&
                        nextLine.match(/^-?\\$[0-9,]+\\.[0-9]{2}$/)) {
                        currentCategory = line;
                        currentSubcategory = null;
                        continue;
                    }

                    // Check if this is a subcategory
                    if (['Cash & Checking'].includes(line) &&
                        nextLine.match(/^-?\\$[0-9,]+\\.[0-9]{2}$/)) {
                        currentSubcategory = line;
                        continue;
                    }

                    // Check if this is an account (name followed by balance)
                    if (nextLine.match(/^-?\\$[0-9,]+\\.[0-9]{2}$/)) {
                        // This is an account
                        accounts.push({
                            name: line,
                            balance: nextLine,
                            group: currentGroup || 'Unknown',
                            category: currentCategory || 'Unknown',
                            subcategory: currentSubcategory || currentCategory || 'Unknown'
                        });
                    }
                }

                return {
                    netWorth: netWorth,
                    accounts: accounts
                };
            }''')

            accounts = accounts_data['accounts']
            net_worth = accounts_data.get('netWorth')

            logger.info(f"Found {len(accounts)} accounts")
            logger.info(f"Net Worth: {net_worth}")

            return accounts

        except Exception as e:
            logger.error(f"Failed to get accounts: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return []

    async def get_transactions(self, account_name: Optional[str] = None, limit: int = 100, from_dashboard: bool = True) -> List[Dict[str, Any]]:
        """
        Get recent transactions.

        Args:
            account_name: Optional account name to filter transactions. If None, gets all recent transactions.
            limit: Maximum number of transactions to retrieve (default: 100)
            from_dashboard: If True, extract from dashboard (default). If False, navigate to transactions page.

        Returns:
            List of transaction dictionaries with keys: name, category, amount, date
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")

        logger.info(f"Fetching transactions{f' for {account_name}' if account_name else ''}...")

        try:
            current_url = self.page.url

            if from_dashboard:
                # Extract transactions from dashboard (more reliable)
                if 'simplifi.quicken.com' not in current_url or 'login' in current_url:
                    await self.page.goto("https://simplifi.quicken.com/", wait_until='networkidle')
                    await asyncio.sleep(3)

                logger.info("Extracting transactions from dashboard...")
            else:
                # Try navigating to transactions page (may timeout)
                if 'transactions' not in current_url:
                    logger.info("Navigating to transactions page...")
                    try:
                        # Click on Transactions link instead of direct URL navigation
                        transactions_link = await self.page.query_selector('a[href*="transactions"]')
                        if transactions_link:
                            await transactions_link.click()
                            await asyncio.sleep(3)
                        else:
                            await self.page.goto("https://simplifi.quicken.com/transactions", wait_until='load', timeout=15000)
                            await asyncio.sleep(3)
                    except Exception as nav_error:
                        logger.warning(f"Could not navigate to transactions page: {nav_error}")
                        logger.info("Falling back to dashboard extraction...")
                        await self.page.goto("https://simplifi.quicken.com/", wait_until='networkidle')
                        await asyncio.sleep(3)

            # Extract transactions from the page
            transactions_data = await self.page.evaluate('''() => {
                const transactions = [];
                const pageText = document.body.innerText;
                const lines = pageText.split('\\n').map(l => l.trim());

                // Find the "Recent Transactions" section
                let startIdx = -1;
                let endIdx = -1;

                for (let i = 0; i < lines.length; i++) {
                    if (lines[i].includes('Recent Transactions')) {
                        startIdx = i;
                    }
                    if (startIdx >= 0 && (
                        lines[i].includes('Recurring') ||
                        lines[i].includes('Bills & Income') ||
                        lines[i].includes('Spending Plan') ||
                        lines[i].includes('Savings Goals')
                    )) {
                        endIdx = i;
                        break;
                    }
                }

                if (startIdx < 0) {
                    return transactions; // Section not found
                }

                if (endIdx < 0) {
                    endIdx = lines.length;
                }

                // Get only non-empty lines in the transactions section
                const transactionLines = [];
                for (let i = startIdx + 1; i < endIdx; i++) {
                    if (lines[i]) {
                        transactionLines.push(lines[i]);
                    }
                }

                // Skip the first line if it's the summary (e.g., "$4,096.17 spent from...")
                let offset = 0;
                if (transactionLines.length > 0 && transactionLines[0].match(/^\\$[0-9,]+\\.[0-9]{2}\\s+spent from/)) {
                    offset = 1;
                }

                // Parse transactions: every 4 lines = 1 transaction (Name, Category, Amount, Date)
                for (let i = offset; i + 3 < transactionLines.length; i += 4) {
                    const name = transactionLines[i];
                    const category = transactionLines[i + 1];
                    const amount = transactionLines[i + 2];
                    const date = transactionLines[i + 3];

                    // Validate this looks like a transaction
                    const isAmount = amount.match(/^[+\\-]?\\$[0-9,]+\\.[0-9]{2}$/);
                    const isDate = date.match(/^[A-Z][a-z]{2}\\s+\\d{1,2}$/);

                    if (isAmount && isDate) {
                        transactions.push({
                            name: name,
                            category: category,
                            amount: amount,
                            date: date
                        });
                    }
                }

                return transactions;
            }''')

            # Filter by account name if provided
            if account_name:
                # Note: Account filtering requires clicking into specific accounts
                # For now, we return all transactions with a warning
                logger.info(f"Note: Filtering by account '{account_name}' not yet implemented, returning all recent transactions")

            transactions = transactions_data[:limit]

            logger.info(f"Retrieved {len(transactions)} transactions")
            return transactions

        except Exception as e:
            logger.error(f"Failed to get transactions: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return []

    async def screenshot(self, filename: str = "screenshot.png"):
        """
        Take a screenshot of the current page.

        Args:
            filename: Output filename for screenshot
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")

        await self.page.screenshot(path=filename, full_page=True)
        logger.info(f"Screenshot saved to {filename}")


async def main():
    """Example usage of the SimplifiAPI."""

    # Get credentials from environment variables
    email = os.getenv('SIMPLIFI_EMAIL')
    password = os.getenv('SIMPLIFI_PASSWORD')

    if not email or not password:
        print("Please set SIMPLIFI_EMAIL and SIMPLIFI_PASSWORD environment variables")
        return

    # Use the API with context manager
    async with SimplifiAPI(headless=False) as api:
        # Login
        if await api.login(email, password):
            print("Logged in successfully!")

            # Take a screenshot
            await api.screenshot("dashboard.png")

            # Import transactions
            account_name = "My Account"  # Replace with actual account name
            csv_file = "5th ave_simplifi.csv"

            if Path(csv_file).exists():
                success = await api.import_transactions(account_name, csv_file)
                if success:
                    print(f"Imported transactions from {csv_file}")

            # Wait a bit to see the results
            await asyncio.sleep(5)
        else:
            print("Login failed")


if __name__ == '__main__':
    asyncio.run(main())
