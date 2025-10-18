#!/usr/bin/env python3
"""
Example usage of the Simplifi API wrapper.
"""

import asyncio
import os
from pathlib import Path
from simplifi_api import SimplifiAPI


async def example_basic_usage():
    """Basic usage example."""
    print("=== Basic Usage Example ===\n")

    # Get credentials from environment
    email = os.getenv('SIMPLIFI_EMAIL', 'your-email@example.com')
    password = os.getenv('SIMPLIFI_PASSWORD', 'your-password')

    # Create API instance with visible browser for debugging
    async with SimplifiAPI(headless=False, slow_mo=500) as api:
        # Login
        print("Logging in...")
        if await api.login(email, password):
            print("✓ Login successful!\n")

            # Take a screenshot of the dashboard
            print("Taking screenshot...")
            await api.screenshot("simplifi_dashboard.png")
            print("✓ Screenshot saved to simplifi_dashboard.png\n")

            # Wait a bit to see the dashboard
            await asyncio.sleep(3)
        else:
            print("✗ Login failed")


async def example_import_transactions():
    """Example of importing transactions."""
    print("=== Transaction Import Example ===\n")

    email = os.getenv('SIMPLIFI_EMAIL')
    password = os.getenv('SIMPLIFI_PASSWORD')

    if not email or not password:
        print("Please set SIMPLIFI_EMAIL and SIMPLIFI_PASSWORD environment variables")
        return

    async with SimplifiAPI(headless=False) as api:
        # Login
        if not await api.login(email, password):
            print("Login failed")
            return

        print("✓ Logged in\n")

        # Import transactions
        # Replace with your actual account name
        account_name = "Cash Account"  # Change this to your actual account name

        # Import from each store
        csv_files = [
            ("5th ave_simplifi.csv", "5th Ave Store"),
            ("phoenix_simplifi.csv", "Phoenix Store"),
            ("scottsdale_simplifi.csv", "Scottsdale Store"),
        ]

        for csv_file, store_name in csv_files:
            if Path(csv_file).exists():
                print(f"Importing {store_name}...")
                success = await api.import_transactions(account_name, csv_file)

                if success:
                    print(f"✓ Imported transactions from {store_name}\n")
                else:
                    print(f"✗ Failed to import from {store_name}\n")

                # Wait between imports
                await asyncio.sleep(2)
            else:
                print(f"⚠ File not found: {csv_file}\n")

        print("All imports complete!")

        # Wait to see results
        await asyncio.sleep(5)


async def example_with_manual_control():
    """Example with manual browser control for debugging."""
    print("=== Manual Control Example ===\n")
    print("This will open a browser window and pause for manual interaction.\n")

    email = os.getenv('SIMPLIFI_EMAIL')
    password = os.getenv('SIMPLIFI_PASSWORD')

    if not email or not password:
        print("Please set SIMPLIFI_EMAIL and SIMPLIFI_PASSWORD environment variables")
        return

    # Create API with slow motion and visible browser
    api = SimplifiAPI(headless=False, slow_mo=1000)

    try:
        await api.start()

        # Login
        print("Logging in...")
        await api.login(email, password)

        # Pause for manual inspection
        print("\nBrowser is open. You can manually interact with it.")
        print("Press Ctrl+C when done...")

        # Keep the browser open
        while True:
            await asyncio.sleep(1)

    except KeyboardInterrupt:
        print("\nClosing browser...")
    finally:
        await api.close()


async def main():
    """Main function to run examples."""
    print("Quicken Simplifi API Examples\n")
    print("Choose an example to run:")
    print("1. Basic usage (login + screenshot)")
    print("2. Import transactions")
    print("3. Manual control (for debugging)")
    print()

    choice = input("Enter choice (1-3): ").strip()

    if choice == "1":
        await example_basic_usage()
    elif choice == "2":
        await example_import_transactions()
    elif choice == "3":
        await example_with_manual_control()
    else:
        print("Invalid choice")


if __name__ == '__main__':
    # Make sure to set environment variables:
    # export SIMPLIFI_EMAIL="your-email@example.com"
    # export SIMPLIFI_PASSWORD="your-password"

    asyncio.run(main())
