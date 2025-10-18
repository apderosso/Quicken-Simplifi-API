#!/usr/bin/env python3
"""
Convert CSV transaction files to Quicken Simplifi import format.

Quicken Simplifi requires CSV files with columns: Date, Payee, Amount, Tags
- Date format: M/D/YYYY (e.g., 1/1/2022, not 01/01/2022)
- Amount: No dollar signs or commas (e.g., 123.45 not $123.45)
- All fields should be filled in (empty fields can cause issues)
"""

import csv
import sys
import argparse
from pathlib import Path
from datetime import datetime


class SimplifiConverter:
    def __init__(self, config):
        """
        Initialize converter with field mapping configuration.

        Args:
            config: Dictionary with keys:
                - date_field: Source CSV column name for date
                - payee_field: Source CSV column name for payee
                - amount_field: Source CSV column name for amount
                - tags: Optional list of static tags or source column name
                - date_format: Input date format (default: %m/%d/%Y)
        """
        self.date_field = config.get('date_field', 'Date')
        self.payee_field = config.get('payee_field', 'Description')
        self.amount_field = config.get('amount_field', 'Consignor Amount')
        self.tags = config.get('tags', [])
        self.input_date_format = config.get('date_format', '%m/%d/%Y')

    def clean_amount(self, amount_str):
        """Remove dollar signs, commas, and extra spaces from amount."""
        if not amount_str or amount_str.strip() == '':
            return '0.00'

        # Remove dollar signs, commas, and extra spaces
        cleaned = amount_str.replace('$', '').replace(',', '').strip()

        try:
            # Convert to float and back to ensure proper formatting
            return f"{float(cleaned):.2f}"
        except ValueError:
            return '0.00'

    def format_date(self, date_str):
        """
        Convert date to Simplifi format: M/D/YYYY (no leading zeros).

        Args:
            date_str: Date string to convert

        Returns:
            Date in M/D/YYYY format
        """
        try:
            # Parse the input date
            date_obj = datetime.strptime(date_str, self.input_date_format)
            # Format without leading zeros
            return f"{date_obj.month}/{date_obj.day}/{date_obj.year}"
        except ValueError:
            # If parsing fails, return as-is
            return date_str

    def get_tags(self, row):
        """Get tags for the transaction."""
        if isinstance(self.tags, list):
            # Static tags
            return '; '.join(self.tags)
        elif isinstance(self.tags, str):
            # Tags from a column
            return row.get(self.tags, '')
        return ''

    def convert_row(self, row):
        """
        Convert a single row to Simplifi format.

        Args:
            row: Dictionary with source CSV row data

        Returns:
            Dictionary with Simplifi format: Date, Payee, Amount, Tags
        """
        return {
            'Date': self.format_date(row.get(self.date_field, '')),
            'Payee': row.get(self.payee_field, ''),
            'Amount': self.clean_amount(row.get(self.amount_field, '')),
            'Tags': self.get_tags(row)
        }

    def convert_file(self, input_path, output_path=None):
        """
        Convert a CSV file to Simplifi format.

        Args:
            input_path: Path to input CSV file
            output_path: Path to output CSV file (default: input_simplifi.csv)
        """
        input_path = Path(input_path)

        if output_path is None:
            output_path = input_path.parent / f"{input_path.stem}_simplifi.csv"
        else:
            output_path = Path(output_path)

        with open(input_path, 'r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)

            with open(output_path, 'w', newline='', encoding='utf-8') as outfile:
                fieldnames = ['Date', 'Payee', 'Amount', 'Tags']
                writer = csv.DictWriter(outfile, fieldnames=fieldnames)

                writer.writeheader()

                for row in reader:
                    converted_row = self.convert_row(row)
                    # Skip rows with zero amounts if desired (optional)
                    if float(converted_row['Amount']) != 0:
                        writer.writerow(converted_row)

        return output_path


def main():
    parser = argparse.ArgumentParser(
        description='Convert CSV files to Quicken Simplifi import format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert with default settings (Date, Description, Consignor Amount)
  python csv_to_simplifi.py input.csv

  # Specify custom field mapping
  python csv_to_simplifi.py input.csv -d "Transaction Date" -p "Vendor" -a "Total"

  # Add tags to all transactions
  python csv_to_simplifi.py input.csv -t "Store1" -t "Consignment"

  # Specify output file
  python csv_to_simplifi.py input.csv -o output.csv
        """
    )

    parser.add_argument('input', help='Input CSV file path')
    parser.add_argument('-o', '--output', help='Output CSV file path (default: input_simplifi.csv)')
    parser.add_argument('-d', '--date-field', default='Date',
                       help='Source column name for date (default: Date)')
    parser.add_argument('-p', '--payee-field', default='Description',
                       help='Source column name for payee (default: Description)')
    parser.add_argument('-a', '--amount-field', default='Consignor Amount',
                       help='Source column name for amount (default: Consignor Amount)')
    parser.add_argument('-t', '--tag', action='append', dest='tags',
                       help='Add tag to all transactions (can be used multiple times)')
    parser.add_argument('--date-format', default='%m/%d/%Y',
                       help='Input date format (default: %%m/%%d/%%Y)')
    parser.add_argument('--include-zero', action='store_true',
                       help='Include transactions with zero amounts')

    args = parser.parse_args()

    config = {
        'date_field': args.date_field,
        'payee_field': args.payee_field,
        'amount_field': args.amount_field,
        'tags': args.tags or [],
        'date_format': args.date_format
    }

    converter = SimplifiConverter(config)

    try:
        output_path = converter.convert_file(args.input, args.output)
        print(f"Successfully converted {args.input}")
        print(f"Output written to: {output_path}")
    except FileNotFoundError:
        print(f"Error: File not found: {args.input}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
