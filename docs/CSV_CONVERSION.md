# CSV to Quicken Simplifi Conversion Guide

## Overview

The CSV conversion tool transforms transaction files into Quicken Simplifi's required import format.

## Simplifi CSV Requirements

Quicken Simplifi requires CSV files with these specific columns:
- **Date**: M/D/YYYY format (e.g., 1/1/2022, not 01/01/2022)
- **Payee**: Transaction description/merchant name
- **Amount**: Numeric value without dollar signs or commas
- **Tags** (Optional): Comma-separated tags for categorization

## Quick Start

```bash
# Basic conversion
python scripts/csv_to_simplifi.py input.csv

# Output will be: input_simplifi.csv
```

## Usage Examples

### Basic Conversion

Convert with default field mapping (Date, Description, Consignor Amount):

```bash
python scripts/csv_to_simplifi.py "5th ave.csv"
```

### Add Tags

Add one or more tags to identify the source:

```bash
python scripts/csv_to_simplifi.py "phoenix.csv" -t "Phoenix Store" -t "Consignment"
```

### Custom Field Mapping

If your CSV has different column names:

```bash
python scripts/csv_to_simplifi.py input.csv \
  -d "Transaction Date" \
  -p "Vendor Name" \
  -a "Net Amount"
```

### Specify Output File

```bash
python scripts/csv_to_simplifi.py input.csv -o output.csv
```

### Include Zero-Amount Transactions

By default, transactions with $0.00 amounts are excluded:

```bash
python scripts/csv_to_simplifi.py input.csv --include-zero
```

## Command-Line Options

```
positional arguments:
  input                 Input CSV file path

optional arguments:
  -h, --help            Show help message
  -o, --output          Output CSV file path (default: input_simplifi.csv)
  -d, --date-field      Source column name for date (default: Date)
  -p, --payee-field     Source column name for payee (default: Description)
  -a, --amount-field    Source column name for amount (default: Consignor Amount)
  -t, --tag             Add tag to all transactions (can be used multiple times)
  --date-format         Input date format (default: %m/%d/%Y)
  --include-zero        Include transactions with zero amounts
```

## Batch Conversion

Convert multiple files at once:

```bash
# Using the provided script
bash scripts/convert_all.sh

# Or manually
python scripts/csv_to_simplifi.py "5th ave.csv" -t "5th Ave Store"
python scripts/csv_to_simplifi.py "phoenix.csv" -t "Phoenix Store"
python scripts/csv_to_simplifi.py "scottsdale.csv" -t "Scottsdale Store"
```

## Importing to Quicken Simplifi

1. Log in to Quicken Simplifi web app
2. Navigate to the account where you want to import transactions
3. Click on the account settings or transactions view
4. Look for "Import Transactions" or similar option
5. Select your generated `*_simplifi.csv` file
6. Review the preview and map any additional fields
7. Confirm the import

## Troubleshooting

### Date Format Issues

If your dates are in a different format, specify it with `--date-format`:

```bash
# For YYYY-MM-DD format
python scripts/csv_to_simplifi.py input.csv --date-format "%Y-%m-%d"

# For DD/MM/YYYY format
python scripts/csv_to_simplifi.py input.csv --date-format "%d/%m/%Y"
```

Common date format codes:
- `%m/%d/%Y` = 10/17/2025 (default)
- `%Y-%m-%d` = 2025-10-17
- `%d/%m/%Y` = 17/10/2025
- `%m-%d-%Y` = 10-17-2025
- `%b %d, %Y` = Oct 17, 2025

### Missing Column Error

If you get a KeyError about missing columns:

1. Check your CSV headers:
   ```bash
   head -n 1 input.csv
   ```

2. Specify the correct column names:
   ```bash
   python scripts/csv_to_simplifi.py input.csv \
     -d "YourDateColumn" \
     -p "YourPayeeColumn" \
     -a "YourAmountColumn"
   ```

### Amount Format Issues

The script automatically handles:
- Dollar signs: `$123.45` → `123.45`
- Commas: `1,234.56` → `1234.56`
- Parentheses for negative: `($123.45)` → `-123.45`
- Extra whitespace
- Empty values (converted to `0.00`)

### Character Encoding Issues

If you see weird characters in the output:

```bash
# Specify encoding explicitly
python scripts/csv_to_simplifi.py input.csv --encoding utf-8
```

## Advanced Usage

### Multiple Tags

Add multiple tags to categorize transactions:

```bash
python scripts/csv_to_simplifi.py sales.csv \
  -t "Online Sales" \
  -t "2025" \
  -t "Q4"
```

### Filter by Date Range

While the script doesn't have built-in date filtering, you can use it with other tools:

```bash
# Filter dates before conversion (requires csvkit)
csvgrep -c Date -r "2025" input.csv | \
  python scripts/csv_to_simplifi.py - -o output.csv
```

### Combine Multiple Files

```bash
# Combine multiple CSV files
cat store1.csv store2.csv store3.csv | \
  python scripts/csv_to_simplifi.py - -o combined_simplifi.csv
```

## Default Field Mapping

The script is pre-configured for consignment sales CSV files:

| Simplifi Field | Default Source Column |
|----------------|----------------------|
| Date           | Date                 |
| Payee          | Description          |
| Amount         | Consignor Amount     |
| Tags           | (manually specified) |

## Notes

- **Zero amounts**: Excluded by default (use `--include-zero` to keep)
- **Categories**: Cannot be imported via CSV - categorize in Simplifi after import
- **Negative amounts**: Represent expenses
- **Positive amounts**: Represent income/deposits
- **Required fields**: Date, Payee, and Amount must all have values

## Example Input/Output

### Input CSV
```csv
Date,Description,Consignor Amount,Store
10/15/2025,Widget Sale,125.50,Phoenix
10/16/2025,Gadget Sale,89.99,Phoenix
```

### Output CSV (with tag)
```csv
Date,Payee,Amount,Tags
10/15/2025,Widget Sale,125.50,Phoenix Store
10/16/2025,Gadget Sale,89.99,Phoenix Store
```

## Support

For issues or questions:
- Check the main [README](../README.md)
- Review the [example usage](../examples/)
- Open an issue on GitHub
