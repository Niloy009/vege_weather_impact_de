"""
data_process_rq1_outdoor.py

Merge top-five outdoor vegetable crop efficiency for a specified region with
that region's annual weather anomalies to produce a combined dataset for RQ1 analysis.

This script performs the following steps:

  1. Reads a CSV file containing the time series for the top-five outdoor crops
     in a region (fields include 'region', 'crop', 'year', 'efficiency_t_per_ha', etc.).
  2. Reads a CSV file containing annual weather anomalies for all regions
     (fields include 'Year' plus '<state>_<metric>_anom' columns).
  3. Extracts the target region name from the crop data (expects a single region).
  4. Filters the weather DataFrame to only include 'Year' and anomaly columns
     matching the target region (prefix '<Region>_').
  5. Normalizes column names to enable joining on the 'year' key.
  6. Merges the two DataFrames on 'year' (left join to retain all crop records).
  7. Logs any years in the crop series without matching weather data.
  8. Writes the merged DataFrame to an output CSV file.

Usage:
    python data_process_rq1_outdoor.py \
        --top5 ../data/top5_outdoor_brandenburg.csv \
        --weather ../data/weather_anomalies_annual.csv \
        --output ../data/merged_outdoor_weather.csv

Exit codes:
    0: Success
    1: Failure (read, merge, or write error)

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
        argparse.Namespace: Arguments with 'top5', 'weather', and 'output'.
    """
    parser = argparse.ArgumentParser(
        description='Merge outdoor crop efficiency with region-specific weather anomalies.'
    )
    parser.add_argument(
        '--top5',
        required=True,
        help='Path to CSV with top-5 outdoor crop efficiency time series.'
    )
    parser.add_argument(
        '--weather',
        required=True,
        help='Path to CSV with annual weather anomalies for all regions.'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Path to output merged CSV file.'
    )
    return parser.parse_args()


def merge_crop_weather(crop_df: pd.DataFrame, weather_df: pd.DataFrame) -> pd.DataFrame:
    """
    Merge the crop efficiency and region-specific weather anomaly DataFrames on year.

    Args:
        crop_df (pd.DataFrame): Crop time series with columns 'region' and 'year'.
        weather_df (pd.DataFrame): Weather anomalies with 'Year' and '<Region>_<metric>_anom'.

    Returns:
        pd.DataFrame: Merged DataFrame including all crop records and
        matching weather anomalies for that region.

    Raises:
        KeyError: If 'region' or 'year' is missing in crop_df, or
                'Year'/'year' is missing in weather_df.
    """
    df_crop = crop_df.copy()
    df_weather = weather_df.copy()

    # Extract target region (expect single unique value)
    if 'region' not in df_crop.columns:
        raise KeyError("Crop DataFrame must contain 'region' column.")
    regions = df_crop['region'].dropna().unique()
    if len(regions) != 1:
        logging.warning('Expected single region; found: %s', regions)
    region_name = str(regions[0])

    # Filter weather columns for the target region
    # Normalize Year column
    if 'Year' in df_weather.columns:
        df_weather = df_weather.rename(columns={'Year': 'year'})
    if 'year' not in df_weather.columns:
        raise KeyError("Weather DataFrame must contain 'Year' or 'year' column.")

    # Select only columns starting with '<Region>_' (case-sensitive match)
    pattern = f"{region_name}_"
    anomaly_cols = [col for col in df_weather.columns
                    if col.startswith(pattern)
                    and col.endswith('_anom')]
    if not anomaly_cols:
        logging.warning('No anomaly columns found for region: %s', region_name)
    # Always include the 'year' column
    df_weather_region = df_weather[['year'] + anomaly_cols].copy()

    # Ensure crop_df has 'year'
    if 'year' not in df_crop.columns:
        raise KeyError("Crop DataFrame must contain 'year' column.")

    # Perform left join on 'year'
    merged = pd.merge(
        df_crop,
        df_weather_region,
        how='left',
        on='year',
        validate='many_to_one'
    )

    # Log unmatched years where all anomaly columns are NA
    if anomaly_cols:
        missing_weather = merged[merged[anomaly_cols].isna().all(axis=1)]['year'].unique()
        if len(missing_weather) > 0:
            logging.warning(
                'No weather anomaly data for years: %s', sorted(missing_weather)
            )

    return merged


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
        logging.info('Reading top-5 crop data from %s', args.top5)
        df_top5 = pd.read_csv(args.top5)
    except Exception as err:
        logging.error('Failed to read top-5 crop file: %s', err)
        sys.exit(1)

    try:
        logging.info('Reading weather anomaly data from %s', args.weather)
        df_weather = pd.read_csv(args.weather)
    except Exception as err:
        logging.error('Failed to read weather anomalies file: %s', err)
        sys.exit(1)

    try:
        logging.info('Merging crop and weather data for region')
        df_merged = merge_crop_weather(df_top5, df_weather)
    except Exception as err:
        logging.error('Error during merge: %s', err)
        sys.exit(1)

    try:
        logging.info('Writing merged data to %s', args.output)
        df_merged.to_csv(args.output, index=False)
    except Exception as err:
        logging.error('Failed to write merged output file: %s', err)
        sys.exit(1)

    logging.info('Crop-weather merge completed successfully.')


if __name__ == '__main__':
    main()
