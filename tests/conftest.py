"""Pytest configuration and fixtures."""

import os
import pytest
from dotenv import load_dotenv


@pytest.fixture(scope="session")
def credentials():
    """Load credentials from .env file."""
    load_dotenv()
    email = os.getenv('SIMPLIFI_EMAIL')
    password = os.getenv('SIMPLIFI_PASSWORD')

    if not email or not password:
        pytest.skip("Missing SIMPLIFI_EMAIL or SIMPLIFI_PASSWORD in .env file")

    return {
        'email': email,
        'password': password
    }


@pytest.fixture
async def api_instance():
    """Create a SimplifiAPI instance for testing.

    Uses headless=False for integration tests so user can interact with 2FA prompts.
    """
    from quicken_simplifi import SimplifiAPI

    # Use headed mode for integration tests to allow 2FA interaction
    api = SimplifiAPI(headless=False, slow_mo=500)
    await api.__aenter__()

    yield api

    await api.__aexit__(None, None, None)


@pytest.fixture
async def authenticated_api(api_instance, credentials):
    """Create and authenticate a SimplifiAPI instance.

    Will prompt for 2FA code interactively in the terminal.
    """
    success = await api_instance.login(
        credentials['email'],
        credentials['password']
    )

    if not success:
        pytest.fail("Failed to authenticate with Simplifi")

    # Wait for dashboard to load
    import asyncio
    await asyncio.sleep(3)

    return api_instance


@pytest.fixture
def sample_dashboard_text():
    """Load sample dashboard content for unit tests."""
    dashboard_file = os.path.join(
        os.path.dirname(__file__),
        '..',
        'data',
        'dashboard_content.txt'
    )

    if not os.path.exists(dashboard_file):
        pytest.skip("Sample dashboard content not available")

    with open(dashboard_file, 'r') as f:
        return f.read()
