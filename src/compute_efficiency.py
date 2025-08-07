"""
compute_efficiency.py

Calculate production efficiency (tonnes per hectare) for vegetable cultivation datasets (outdoor or protected).

This script performs the following steps:

  1. Reads a CSV file containing cleaned vegetable production data
     (fields include 'crop', 'harvested_t', and 'cultivated_ha').
  2. Drops rows where the 'crop' column equals 'total' (case-insensitive).
  3. Verifies that required columns ('harvested_t' and 'cultivated_ha') exist,
     raising a KeyError if missing.
  4. Computes a new column 'efficiency_t_per_ha' as harvested_t /
     cultivated_ha for rows with positive area; sets NA otherwise.
  5. Logs progress and errors to stderr at INFO and ERROR levels.
  6. Writes the augmented DataFrame to a specified output CSV file.

Usage:
    python compute_efficiency.py --input ../data/cleaned_vegetable_outdoor.csv \
        --output ../data/vegetables_efficiency_outdoor.csv

Exit codes:
    0: Success
    1: Failure (read, computation, or write error)

Dependencies:
    pandas, argparse, logging, sys
"""

import argparse
import logging
import sys

import pandas as pd


def parse_args() -> argparse.Namespace:
    """
    Parse command-line arguments.

    Returns:
        argparse.Namespace: Parsed arguments with 'input' and 'output'.
    """
    parser = argparse.ArgumentParser(
        description=(
            'Compute production efficiency (t/ha) for vegetable datasets.'
        )
    )
    parser.add_argument(
        '--input',
        required=True,
        help='Path to input CSV file containing cleaned vegetable data.'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Path to output CSV file to write efficiency results.'
    )
    return parser.parse_args()


def compute_efficiency(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute production efficiency (tonnes per hectare) after dropping total rows.

    Args:
        df (pd.DataFrame): DataFrame containing 'crop', 'harvested_t',
            and 'cultivated_ha' columns.

    Returns:
        pd.DataFrame: Copy of input with rows dropped for 'total' crops and
            'efficiency_t_per_ha' column added.

    Raises:
        KeyError: If required columns are missing.
    """
    df_clean = df.copy()

    # Drop rows where crop == 'total'
    if 'crop' in df_clean.columns:
        df_clean = df_clean[
            df_clean['crop'].astype(str).str.lower() != 'total'
        ]
    else:
        logging.warning("Column 'crop' not found; skipping drop of total rows.")

    # Ensure required columns exist
    required_cols = ['harvested_t', 'cultivated_ha']
    for col in required_cols:
        if col not in df_clean.columns:
            raise KeyError(f"Missing required column: '{col}'")

    # Compute efficiency
    df_clean['efficiency_t_per_ha'] = df_clean.apply(
        lambda row: (
            row.harvested_t / row.cultivated_ha
            if row.cultivated_ha and row.cultivated_ha > 0 else pd.NA
        ),
        axis=1
    )
    return df_clean


def main() -> None:
    """
    Main entry point for the script.
    """
    args = parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format='%(levelname)s: %(message)s'
    )

    try:
        logging.info('Reading input data from %s', args.input)
        df = pd.read_csv(args.input)
    except Exception as err:
        logging.error('Failed to read input file: %s', err)
        sys.exit(1)

    try:
        logging.info('Computing efficiency (t/ha)')
        df_eff = compute_efficiency(df)
    except Exception as err:
        logging.error('Error during efficiency computation: %s', err)
        sys.exit(1)

    try:
        logging.info('Writing results to %s', args.output)
        df_eff.to_csv(args.output, index=False)
    except Exception as err:
        logging.error('Failed to write output file: %s', err)
        sys.exit(1)

    logging.info('Efficiency computation completed successfully.')


if __name__ == '__main__':
    main()
