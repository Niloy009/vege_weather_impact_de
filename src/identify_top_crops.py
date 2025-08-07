"""
identify_top_crops.py

Identify the top five most efficient vegetable crops in a given region,
then output time series data for those crops (both outdoor and protected).

This script performs the following steps:

  1. Reads a CSV file containing production efficiency data
     (fields include 'region', 'crop', 'efficiency_t_per_ha', and 'year').
  2. Filters records for a specified region (e.g., 'Brandenburg').
  3. Drops any rows where 'crop' is missing or efficiency is NA.
  4. Calculates the mean efficiency per crop over all years in the region.
  5. Selects the five crops with the highest average efficiency.
  6. Filters the original regional dataset to include only those top-five crops.
  7. Writes the filtered dataset to an output CSV file.

Usage:
    python identify_top_crops.py \
        --input ../data/vegetables_efficiency_outdoor.csv \
        --region Brandenburg \
        --output ../data/top5_outdoor_brandenburg.csv

Exit codes:
    0: Success
    1: Failure (read, processing, or write error)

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
        argparse.Namespace: Parsed arguments with 'input', 'region', and 'output'.
    """
    parser = argparse.ArgumentParser(
        description='Identify top 5 most efficient crops in a region.'
    )
    parser.add_argument(
        '--input',
        required=True,
        help='Path to input CSV with efficiency data.'
    )
    parser.add_argument(
        '--region',
        required=True,
        help='Region name to filter (e.g., Brandenburg).'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Path to output CSV for top-five crops time series.'
    )
    return parser.parse_args()


def identify_top5(df: pd.DataFrame, region: str) -> pd.DataFrame:
    """
    Identify the five crops with highest mean efficiency in the given region
    and return their time series records.

    Args:
        df (pd.DataFrame): Efficiency DataFrame with columns 'region', 'crop',
            'efficiency_t_per_ha', 'year'.
        region (str): Name of region to filter.

    Returns:
        pd.DataFrame: Subset of df containing only the top-five crops in region.

    Raises:
        KeyError: If required columns are missing.
    """
    required_cols = ['region', 'crop', 'efficiency_t_per_ha', 'year']
    for col in required_cols:
        if col not in df.columns:
            raise KeyError(f"Missing required column: '{col}'")

    # Filter by region
    regional_df = df[df['region'].astype(str).str.lower() == region.lower()].copy()

    # Drop rows with missing crop or efficiency
    regional_df = regional_df.dropna(subset=['crop', 'efficiency_t_per_ha'])

    # Compute mean efficiency per crop
    mean_eff = (
        regional_df
        .groupby('crop')['efficiency_t_per_ha']
        .mean()
        .sort_values(ascending=False)
    )

    # Select top 5 crops
    top5_crops = mean_eff.head(5).index.tolist()
    logging.info('Top 5 crops in %s: %s', region, top5_crops)

    # Filter original regional data for top 5
    top5_df = regional_df[regional_df['crop'].isin(top5_crops)].copy()
    return top5_df


def main() -> None:
    """
    Main entry point of the script.
    """
    args = parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format='%(levelname)s: %(message)s'
    )

    try:
        logging.info('Reading efficiency data from %s', args.input)
        df = pd.read_csv(args.input)
    except Exception as err:
        logging.error('Failed to read input file: %s', err)
        sys.exit(1)

    try:
        logging.info('Identifying top 5 crops for region %s', args.region)
        top5_df = identify_top5(df, args.region)
    except Exception as err:
        logging.error('Error during top-5 identification: %s', err)
        sys.exit(1)

    try:
        logging.info('Writing top 5 time series to %s', args.output)
        top5_df.to_csv(args.output, index=False)
    except Exception as err:
        logging.error('Failed to write output file: %s', err)
        sys.exit(1)

    logging.info('Top-5 crop identification completed successfully.')


if __name__ == '__main__':
    main()
