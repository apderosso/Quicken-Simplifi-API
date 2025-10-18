"""Integration tests for SimplifiAPI requiring browser automation."""

import pytest
import asyncio


@pytest.mark.integration
@pytest.mark.requires_auth
@pytest.mark.slow
async def test_login(authenticated_api):
    """Test successful login to Simplifi."""
    # If we got an authenticated_api fixture, login succeeded
    assert authenticated_api is not None
    assert authenticated_api.page is not None
    assert authenticated_api.browser is not None

    # Verify we're on the dashboard
    url = authenticated_api.page.url
    assert 'simplifi' in url.lower()


@pytest.mark.integration
@pytest.mark.requires_auth
@pytest.mark.slow
async def test_get_accounts(authenticated_api):
    """Test account extraction from dashboard."""
    accounts = await authenticated_api.get_accounts()

    assert len(accounts) > 0, "Should extract at least one account"

    # Verify account structure
    for account in accounts:
        assert 'name' in account, "Account should have a name"
        assert 'balance' in account, "Account should have a balance"
        assert 'group' in account, "Account should have a group"

        # Balance should be a string with $ and numbers
        assert '$' in account['balance'] or account['balance'] == 'N/A'

    # Verify we have multiple groups
    groups = set(acc['group'] for acc in accounts)
    assert len(groups) >= 1, "Should have at least one account group"


@pytest.mark.integration
@pytest.mark.requires_auth
@pytest.mark.slow
async def test_get_transactions(authenticated_api):
    """Test transaction extraction from dashboard."""
    transactions = await authenticated_api.get_transactions(limit=10)

    assert len(transactions) > 0, "Should extract at least one transaction"

    # Verify transaction structure
    for trans in transactions:
        assert 'name' in trans, "Transaction should have a name"
        assert 'category' in trans, "Transaction should have a category"
        assert 'amount' in trans, "Transaction should have an amount"
        assert 'date' in trans, "Transaction should have a date"

        # Amount should match pattern
        import re
        assert re.match(r'^[+\-]?\$[0-9,]+\.[0-9]{2}$', trans['amount']), \
            f"Amount {trans['amount']} should match currency pattern"

        # Date should match pattern
        assert re.match(r'^[A-Z][a-z]{2}\s+\d{1,2}$', trans['date']), \
            f"Date {trans['date']} should match date pattern"


@pytest.mark.integration
@pytest.mark.requires_auth
@pytest.mark.slow
async def test_screenshot(authenticated_api, tmp_path):
    """Test taking a screenshot."""
    screenshot_path = tmp_path / "test_screenshot.png"

    await authenticated_api.screenshot(str(screenshot_path))

    assert screenshot_path.exists(), "Screenshot file should be created"
    assert screenshot_path.stat().st_size > 0, "Screenshot should not be empty"
