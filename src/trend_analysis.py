"""
trend_analysis.py

Aggregate annual cultivated area and efficiency for the top-five outdoor
vegetable crops by area in each German state, then detect temporal trends
and generate visualizations for RQ3 analysis.

This script performs the following steps:
1. Read cleaned outdoor vegetable data from CSV.
2. Compute 'efficiency_t_per_ha' if missing, using 'harvested_t' and 'cultivated_ha'.
3. For each state:
   a. Filter data for that state.
   b. For each year (2010–2024):
      i. Select the five crops with largest 'cultivated_ha'.
     ii. Compute 'total_area' as the sum of 'cultivated_ha' for top five.
    iii. Compute 'mean_efficiency' as the mean of 'efficiency_t_per_ha' for top five.
   c. Aggregate these annual metrics into a DataFrame.
4. Detect trend for each metric ('total_area' and 'mean_efficiency') by computing slope using covariance/variance and classifying as increasing/declining/stable.
5. Save per-state aggregated CSVs, trend result CSVs, and generate line plot PNGs per state.

Usage:
    python trend_analysis.py \
        --cleaned ../data/cleaned_vegetable_outdoor.csv  \
        --aggregated_dir ../results/aggregated_trends/ \
        --results_dir ../results/rq3/ \
        --figures_dir ../results/figures/rq3/

Exit codes:
    0: Success
    1: Failure (file read/write or processing error)

Dependencies:
    pandas
    numpy
    matplotlib
    argparse
    logging
    sys
    os
"""

import argparse
import logging
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def parse_args() -> argparse.Namespace:
    """
    Parse command-line arguments for trend analysis.

    Returns:
        argparse.Namespace: Parsed arguments with attributes:
            cleaned (str): Path to cleaned input CSV.
            aggregated_dir (str): Directory for aggregated output CSVs.
            results_dir (str): Directory for trend result CSVs.
            figures_dir (str): Directory for generated plot PNGs.
    """
    parser = argparse.ArgumentParser(
        description='Detect temporal trends in crop area and efficiency.'
    )
    parser.add_argument(
        '--cleaned',
        required=True,
        help='Path to cleaned outdoor vegetable CSV.'
    )
    parser.add_argument(
        '--aggregated_dir',
        required=True,
        help='Directory to save aggregated per-state CSVs.'
    )
    parser.add_argument(
        '--results_dir',
        required=True,
        help='Directory to save trend result CSVs.'
    )
    parser.add_argument(
        '--figures_dir',
        required=True,
        help='Directory to save generated plot PNGs.'
    )
    return parser.parse_args()


def compute_efficiency_if_missing(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ensure DataFrame contains 'efficiency_t_per_ha', computing it if missing.

    Compute efficiency by dividing 'harvested_t' by 'cultivated_ha'.

    Args:
        df (pd.DataFrame): DataFrame with 'harvested_t' and 'cultivated_ha'
            if 'efficiency_t_per_ha' is absent.

    Returns:
        pd.DataFrame: DataFrame with 'efficiency_t_per_ha' column.

    Raises:
        KeyError: If required columns for computation are missing.
    """
    if 'efficiency_t_per_ha' not in df.columns:
        required = {'harvested_t', 'cultivated_ha'}
        if required.issubset(df.columns):
            df = df.copy()
            df['efficiency_t_per_ha'] = (
                df['harvested_t'] / df['cultivated_ha']
            )
            logging.info(
                'Computed efficiency_t_per_ha from harvested_t and cultivated_ha.'
            )
        else:
            raise KeyError(
                "Cannot compute efficiency: 'harvested_t' and "
                "'cultivated_ha' required."
            )
    return df


def detect_trend(agg_df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute linear trend slope via covariance/variance and classify.

    Args:
        agg_df (pd.DataFrame): DataFrame with 'year', 'total_area',
            and 'mean_efficiency'.

    Returns:
        pd.DataFrame: Trends DataFrame with columns ['metric', 'slope', 'trend'].
    """
    results = []
    x = agg_df['year'].values
    x_mean = x.mean() if x.size else np.nan

    for metric in ('total_area', 'mean_efficiency'):
        y = agg_df[metric].values
        if x.size < 2 or np.isclose(x, x_mean).all() or np.isnan(y).all():
            logging.warning('Skipping trend for %s: insufficient data.', metric)
            slope = np.nan
            trend = 'insufficient data'
        else:
            y_mean = y.mean()
            cov = ((x - x_mean) * (y - y_mean)).sum()
            var = ((x - x_mean) ** 2).sum()
            slope = cov / var if var else np.nan
            if slope > 0:
                trend = 'increasing'
            elif slope < 0:
                trend = 'declining'
            else:
                trend = 'stable'

        results.append({
            'metric': metric,
            'slope': slope,
            'trend': trend,
        })

    return pd.DataFrame(results)


def plot_for_state(agg_df: pd.DataFrame, fig_dir: str) -> None:
    """
    Generate line plots for each metric and save as PNGs.

    Args:
        agg_df (pd.DataFrame): Aggregated metrics with 'year',
            'total_area', 'mean_efficiency'.
        fig_dir (str): Directory to save plots.
    """
    os.makedirs(fig_dir, exist_ok=True)

    for metric in ('total_area', 'mean_efficiency'):
        plt.figure()
        plt.plot(agg_df['year'], agg_df[metric], marker='o')
        plt.xlabel('Year')
        plt.ylabel(metric.replace('_', ' ').title())
        plt.title(f'{metric.replace("_", " ").title()} Trend')
        file_path = os.path.join(fig_dir, f'{metric}_trend.png')
        plt.savefig(file_path, bbox_inches='tight')
        plt.close()


def main() -> None:
    """
    Main execution: reads data, processes each state, and saves outputs.

    Exit codes:
        0: Success
        1: Failure (file read/write or processing error)
    """
    args = parse_args()
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

    try:
        df_clean = pd.read_csv(args.cleaned)
    except Exception as e:
        logging.error('Failed to read cleaned data: %s', e)
        sys.exit(1)

    try:
        df_clean = compute_efficiency_if_missing(df_clean)
    except KeyError as e:
        logging.error(e)
        sys.exit(1)

    os.makedirs(args.aggregated_dir, exist_ok=True)
    os.makedirs(args.results_dir, exist_ok=True)
    os.makedirs(args.figures_dir, exist_ok=True)

    for state in df_clean['region'].unique():
        logging.info('Processing state: %s', state)
        df_state = df_clean[
            df_clean['region'].astype(str).str.lower() == state.lower()
        ]
        records = []

        for year in sorted(df_state['year'].unique()):
            df_year = df_state[df_state['year'] == year]
            top5 = df_year.nlargest(5, 'cultivated_ha')
            total_area = top5['cultivated_ha'].sum()
            mean_eff = top5['efficiency_t_per_ha'].mean()
            records.append({
                'year': year,
                'total_area': total_area,
                'mean_efficiency': mean_eff,
            })

        agg = pd.DataFrame(records)
        agg_path = os.path.join(args.aggregated_dir, f'aggregated_{state}.csv')
        os.makedirs(os.path.dirname(agg_path) or '.', exist_ok=True)
        agg.to_csv(agg_path, index=False)

        trends = detect_trend(agg)
        trends['region'] = state
        res_path = os.path.join(args.results_dir, f'rq3_trends_{state}.csv')
        os.makedirs(os.path.dirname(res_path) or '.', exist_ok=True)
        trends.to_csv(res_path, index=False)

        plot_for_state(agg, os.path.join(args.figures_dir, state))

    logging.info('Trend analysis for all states completed.')


if __name__ == '__main__':
    main()
