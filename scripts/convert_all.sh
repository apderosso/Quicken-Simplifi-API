#!/bin/bash
# Batch convert all store CSV files to Simplifi format

echo "Converting all store CSV files to Quicken Simplifi format..."
echo ""

# Convert each store file with appropriate tags
python3 csv_to_simplifi.py "5th ave.csv" -t "5th Ave Store"
python3 csv_to_simplifi.py "phoenix.csv" -t "Phoenix Store"
python3 csv_to_simplifi.py "scottsdale.csv" -t "Scottsdale Store"

echo ""
echo "Conversion complete! Generated files:"
ls -lh *_simplifi.csv
