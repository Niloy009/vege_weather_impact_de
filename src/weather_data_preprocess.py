"""
weather_data_preprocess.py: CLI tool to load, clean, and merge regional weather datasets.

Usage:
    weather_data_preprocess.py \
        --rain-path ../data/regional_averages_rain_mm.xlsx \
        --sun-path ../data/regional_averages_sun_h.xlsx \
        --temp-path ../data/regional_averages_temp_C.xlsx \
        --start-year 2010 \
        --end-year 2024 \
        --output ..data/cleaned_weather_combined_2010_2024.csv \
        [--rain-suffix SUFFIX] \
        [--sun-suffix SUFFIX] \
        [--temp-suffix SUFFIX]
"""

import argparse
import sys
import pandas as pd


def load_and_prepare(path: str, value_suffix: str) -> pd.DataFrame:
    """
    Load an Excel file and prepare measurement columns.

    Args:
        path: Excel file path.
        value_suffix: Suffix to append to measurement columns.

    Returns:
        DataFrame with 'Jahr' and suffixed measurement columns.
    """
    df = pd.read_excel(path)

    # Drop duplicate 'Jahr.1' if present
    if 'Jahr.1' in df.columns:
        df = df.drop(columns=['Jahr.1'])

    # Rename all measurement columns
    rename_map = {
        col: f"{col}{value_suffix}"
        for col in df.columns
        if col != 'Jahr'
    }
    df = df.rename(columns=rename_map)

    return df


def parse_args() -> argparse.Namespace:
    """
    Parse and return command-line arguments.

    Returns:
        Namespace with parsed arguments.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Load, clean, and merge rain, sun, and temperature datasets "
            "into one CSV."
        )
    )

    parser.add_argument(
        '--rain-path', required=True,
        help='Path to rain Excel file.'
    )
    parser.add_argument(
        '--sun-path', required=True,
        help='Path to sun hours Excel file.'
    )
    parser.add_argument(
        '--temp-path', required=True,
        help='Path to temperature Excel file.'
    )
    parser.add_argument(
        '--start-year', type=int, required=True,
        help='Start year filter (inclusive).'
    )
    parser.add_argument(
        '--end-year', type=int, required=True,
        help='End year filter (inclusive).'
    )
    parser.add_argument(
        '--output', required=True,
        help='Output CSV file path.'
    )
    parser.add_argument(
        '--rain-suffix', default='_rain_mm',
        help='Suffix for rain columns.'
    )
    parser.add_argument(
        '--sun-suffix', default='_sun_h',
        help='Suffix for sun columns.'
    )
    parser.add_argument(
        '--temp-suffix', default='_temp_C',
        help='Suffix for temp columns.'
    )

    return parser.parse_args()


def main():
    """Main entry point for data processing and saving."""
    args = parse_args()

    # Load each dataset into a DataFrame
    rain_df = load_and_prepare(args.rain_path, args.rain_suffix)
    sun_df = load_and_prepare(args.sun_path, args.sun_suffix)
    temp_df = load_and_prepare(args.temp_path, args.temp_suffix)

    # Create a filter for the specified year range
    mask = lambda df: (
        (df['Jahr'] >= args.start_year) &
        (df['Jahr'] <= args.end_year)
    )
    rain_df = rain_df[mask(rain_df)]
    sun_df = sun_df[mask(sun_df)]
    temp_df = temp_df[mask(temp_df)]

    # Merge datasets on 'Jahr'
    merged = rain_df.merge(
        sun_df, on='Jahr', how='outer'
    ).merge(
        temp_df, on='Jahr', how='outer'
    )

    # Rename 'Jahr' to 'Year' for clarity
    merged = merged.rename(columns={'Jahr': 'Year'})

    # Save the merged DataFrame to CSV
    try:
        merged.to_csv(args.output, index=False)
        print(f"Merged CSV saved to: {args.output}")
    except IOError as err:
        sys.exit(f"Error writing CSV file: {err}")


if __name__ == '__main__':
    main()