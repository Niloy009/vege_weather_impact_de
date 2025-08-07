"""
vegetable_data_preprocess.py: CLI tool to load, clean, and save the vegetable growing dataset (outdoor or protected cover).

This script reads an Excel file, cleans the data by renaming columns,
forward-filling group labels, converting numeric types, and dropping
specified rows. The cleaned dataset is then saved as a CSV file.

Usage:
    vegetable_data_preprocess.py \
        --input ../data/vegetable_growing_outdoor_regional_02.xlsx \
        --output ../data/cleaned_vegetable_outdoor.csv \
        [--skip-rows SKIP_ROWS] \
        [--drop-first DROP_FIRST] \
        [--drop-last DROP_LAST]

Defaults:
    --skip-rows 3      Number of header rows to skip when reading.
    --drop-first 1     Number of rows to drop at the beginning after cleaning.
    --drop-last 3      Number of rows to drop at the end after cleaning.
"""

import argparse
from pathlib import Path
import pandas as pd
import sys


def load_raw_data(filepath: Path, skip_rows: int) -> pd.DataFrame:
    """
    Load raw Excel data into a DataFrame.

    Args:
        filepath: Path to the .xlsx file.
        skip_rows: Number of rows to skip at the top of the sheet.

    Returns:
        Raw pandas DataFrame without header parsing.
    """
    try:
        df = pd.read_excel(filepath, header=None, skiprows=skip_rows)
    except Exception as err:
        sys.exit(f"Error reading Excel file {filepath}: {err}")
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and tidy the raw DataFrame.

    Steps:
    1. Rename columns to ['year', 'region', 'crop', 'holdings', 'cultivated_ha', 'harvested_t'].
    2. Forward-fill 'year' and 'region' so every row is labeled.
    3. Convert numeric columns to float, coercing errors to NaN.

    Args:
        df: Raw pandas DataFrame.

    Returns:
        Cleaned pandas DataFrame with proper column names and types.
    """
    df = df.copy()

    # Assign meaningful column names
    df.columns = [
        'year', 'region', 'crop', 'holdings', 'cultivated_ha', 'harvested_t'
    ]

    # Forward-fill 'year' and 'region' to propagate group labels
    df['year'] = df['year'].ffill()
    df['region'] = df['region'].ffill()

    # Convert columns to numeric, setting non-numeric to NaN
    for col in ['holdings', 'cultivated_ha', 'harvested_t']:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    return df


def save_to_csv(df: pd.DataFrame, output_path: Path) -> None:
    """
    Save the DataFrame to a CSV file without the index.

    Args:
        df: pandas DataFrame to save.
        output_path: Path for the output CSV file.
    """
    try:
        df.to_csv(output_path, index=False)
    except Exception as err:
        sys.exit(f"Error writing CSV file {output_path}: {err}")


def parse_args() -> argparse.Namespace:
    """
    Parse command-line arguments.

    Returns:
        Namespace with parsed CLI arguments.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Load, clean, and save vegetable growing data "
            "from an Excel file to CSV."
        )
    )

    parser.add_argument(
        '--input', required=True, type=Path,
        help='Path to raw vegetable Excel file.'
    )
    parser.add_argument(
        '--output', required=True, type=Path,
        help='Output CSV file path.'
    )
    parser.add_argument(
        '--skip-rows', type=int, default=3,
        help='Header rows to skip in the Excel file.'
    )
    parser.add_argument(
        '--drop-first', type=int, default=1,
        help='Number of rows to drop at the start after cleaning.'
    )
    parser.add_argument(
        '--drop-last', type=int, default=3,
        help='Number of rows to drop at the end after cleaning.'
    )

    return parser.parse_args()


def main():
    """Main function to orchestrate loading, cleaning, and saving."""
    args = parse_args()

    # 1) Load raw data
    raw_df = load_raw_data(args.input, args.skip_rows)

    # 2) Clean DataFrame
    clean_df = clean_data(raw_df)

    # 3) Drop specified rows
    if args.drop_first > 0:
        clean_df = clean_df.drop(clean_df.index[:args.drop_first])
    if args.drop_last > 0:
        clean_df = clean_df.drop(clean_df.index[-args.drop_last:])

    # 4) Save to CSV
    save_to_csv(clean_df, args.output)

    # 5) Print summary
    print(f"Cleaned dataset saved to: {args.output}")
    print(f"Shape: {clean_df.shape[0]} rows × {clean_df.shape[1]} columns")


if __name__ == '__main__':
    main()
