"""
weather_anomaly_calculation.py

Compute annual weather anomalies for temperature, precipitation, and
sunshine hours across German states, relative to the 2010-2024 baseline.

This script performs the following steps:

  1. Reads a CSV file containing annual weather data from 2010 to 2024
     (columns: 'Year', '<state>_rain_mm', '<state>_temp_C', '<state>_sun_h').
  2. Calculates the baseline mean for each weather variable column over
     the full period (2010-2024).
  3. Subtracts the baseline mean from each annual value to yield anomalies.
  4. Renames each column by appending '_anom' (e.g., 'Brandenburg_temp_C_anom').
  5. Writes the anomaly DataFrame to an output CSV file.

Usage:
    python weather_anomaly_calculation.py \
        --input ../data/cleaned_weather_combined_2010_2024.csv \
        --output ../data/weather_anomalies_annual.csv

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
        argparse.Namespace: Arguments namespace with 'input' and 'output'.
    """
    parser = argparse.ArgumentParser(
        description='Compute annual weather anomalies (2010-2024 baseline)'
    )
    parser.add_argument(
        '--input',
        required=True,
        help='Path to cleaned annual weather CSV (2010-2024)'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Path to output CSV with annual anomalies'
    )
    return parser.parse_args()


def compute_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute annual anomalies by subtracting baseline mean (2010-2024) from each value.

    Args:
        df (pd.DataFrame): DataFrame with 'Year' and weather columns.

    Returns:
        pd.DataFrame: DataFrame of anomalies with 'Year' and '<col>_anom' columns.

    Raises:
        KeyError: If 'Year' column is missing.
    """
    if 'Year' not in df.columns:
        raise KeyError("Missing required column: 'Year'")

    # Identify weather metric columns (exclude 'Year')
    metric_cols = [col for col in df.columns if col != 'Year']

    # Compute baseline means
    baseline = df[metric_cols].mean()
    logging.info('Baseline means computed for %d metrics', len(metric_cols))

    # Subtract baseline to get anomalies
    anomalies = df[metric_cols] - baseline

    # Rename columns to include '_anom'
    anomalies.columns = [f"{col}_anom" for col in metric_cols]

    # Combine Year and anomalies
    result = pd.concat([df[['Year']], anomalies], axis=1)
    return result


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
        logging.info('Reading weather data from %s', args.input)
        df = pd.read_csv(args.input)
    except Exception as err:
        logging.error('Failed to read input file: %s', err)
        sys.exit(1)

    try:
        logging.info('Computing annual weather anomalies')
        df_anom = compute_anomalies(df)
    except Exception as err:
        logging.error('Error during anomaly computation: %s', err)
        sys.exit(1)

    try:
        logging.info('Writing anomalies to %s', args.output)
        df_anom.to_csv(args.output, index=False)
    except Exception as err:
        logging.error('Failed to write output file: %s', err)
        sys.exit(1)

    logging.info('Weather anomaly calculation completed successfully.')


if __name__ == '__main__':
    main()
