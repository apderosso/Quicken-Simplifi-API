"""Unit tests for SimplifiAPI that don't require browser automation."""

import pytest
import re


@pytest.mark.unit
def test_transaction_extraction_logic(sample_dashboard_text):
    """Test transaction extraction logic with saved dashboard data."""
    lines = [line.strip() for line in sample_dashboard_text.split('\n')]

    # Find "Recent Transactions" section
    start_idx = -1
    end_idx = len(lines)

    for i, line in enumerate(lines):
        if 'Recent Transactions' in line:
            start_idx = i
        elif start_idx != -1 and ('Bills & Income' in line or 'Recurring' in line or
                                   'Spending Plan' in line or 'Savings Goals' in line):
            end_idx = i
            break

    assert start_idx != -1, "Should find 'Recent Transactions' section"

    # Get non-empty lines in the section
    transaction_lines = [line for line in lines[start_idx + 1:end_idx] if line]

    # Skip summary line if it exists
    offset = 0
    if transaction_lines and '$' in transaction_lines[0] and 'spent' in transaction_lines[0]:
        offset = 1

    # Parse every 4 lines as: Name, Category, Amount, Date
    transactions = []
    for i in range(offset, len(transaction_lines) - 3, 4):
        name = transaction_lines[i]
        category = transaction_lines[i + 1]
        amount = transaction_lines[i + 2]
        date = transaction_lines[i + 3]

        is_amount = bool(re.match(r'^[+\-]?\$[0-9,]+\.[0-9]{2}$', amount))
        is_date = bool(re.match(r'^[A-Z][a-z]{2}\s+\d{1,2}$', date))

        if is_amount and is_date:
            transactions.append({
                'name': name,
                'category': category,
                'amount': amount,
                'date': date
            })

    assert len(transactions) > 0, "Should extract at least one transaction"
    assert len(transactions) == 34, f"Expected 34 transactions, got {len(transactions)}"

    # Verify first transaction
    assert transactions[0]['name'] == 'Chick-fil-a'
    assert transactions[0]['category'] == 'Fast Food'
    assert transactions[0]['amount'] == '$2.55'
    assert transactions[0]['date'] == 'Oct 17'


@pytest.mark.unit
def test_amount_pattern_validation():
    """Test amount regex pattern matching."""
    pattern = r'^[+\-]?\$[0-9,]+\.[0-9]{2}$'

    # Valid amounts
    assert re.match(pattern, '$2.55')
    assert re.match(pattern, '$1,234.56')
    assert re.match(pattern, '+$11.10')
    assert re.match(pattern, '-$99.99')

    # Invalid amounts
    assert not re.match(pattern, '$2.5')  # Missing digit
    assert not re.match(pattern, '2.55')  # Missing $
    assert not re.match(pattern, '$2')  # Missing cents
    assert not re.match(pattern, 'abc')  # Not a number


@pytest.mark.unit
def test_date_pattern_validation():
    """Test date regex pattern matching."""
    pattern = r'^[A-Z][a-z]{2}\s+\d{1,2}$'

    # Valid dates
    assert re.match(pattern, 'Oct 17')
    assert re.match(pattern, 'Jan 1')
    assert re.match(pattern, 'Dec 31')

    # Invalid dates
    assert not re.match(pattern, 'oct 17')  # Lowercase
    assert not re.match(pattern, 'October 17')  # Full month name
    assert not re.match(pattern, '10/17')  # Numeric format
    assert not re.match(pattern, 'Oct17')  # Missing space
