"""
rq1_analysis.py

Analyze relationships between annual weather anomalies and outdoor crop efficiency
for Brandenburg to address RQ1, including correlation and regression analysis (overall
and per-crop).

This script performs the following steps:

  1. Reads a merged CSV of outdoor crop efficiency and region-specific weather anomalies
     (fields include 'crop', 'year', 'efficiency_t_per_ha', and '<metric>_anom').
  2. Identifies anomaly columns (suffix '_anom').
  3. Computes Pearson correlation coefficients between each anomaly metric and
     crop efficiency (overall and per crop), writing a summary CSV.
  4. Fits linear regression models (efficiency ~ anomaly) for each metric:
     - **Overall**: one regression pooled across all crops
     - **Per-crop**: separate regressions for each crop
     Extracts slope, intercept, R², and p-value; writes results to CSVs.
  5. Generates scatter plots of efficiency vs. each anomaly metric,
     overlaying the fitted overall regression line, saving PNGs to a specified directory.

Usage:
    python rq1_analysis.py \
        --input ../data/merged_outdoor_weather.csv \
        --corr ../results/corr/rq1/rq1_correlations.csv \
        --reg_all ../results/reg/rq1/rq1_regressions.csv \
        --reg_crop ../results/reg/rq1/rq1_regressions_by_crop.csv \
        --figures ../results/figures/rq1/

Exit codes:
    0: Success
    1: Failure (read, analysis, or write error)

Dependencies:
    pandas, numpy, scipy.stats, statsmodels.api, matplotlib,
    argparse, logging, sys, os
"""

import argparse
import logging
import os
import sys

import pandas as pd
import numpy as np
from scipy.stats import pearsonr
import statsmodels.api as sm
import matplotlib.pyplot as plt


def parse_args() -> argparse.Namespace:
    """
    Parse command-line arguments.

    Returns:
        argparse.Namespace: Arguments for input/output paths.
    """
    parser = argparse.ArgumentParser(
        description='Compute correlations and (overall + per-crop) regressions for RQ1.'
    )
    parser.add_argument(
        '--input', required=True,
        help='Path to merged CSV file for RQ1.'
    )
    parser.add_argument(
        '--corr', required=True,
        help='Path to output CSV for correlation summary.'
    )
    parser.add_argument(
        '--reg_all', required=True,
        help='Path to output CSV for overall regression results.'
    )
    parser.add_argument(
        '--reg_crop', required=True,
        help='Path to output CSV for per-crop regression results.'
    )
    parser.add_argument(
        '--figures', required=True,
        help='Directory to save scatter plot PNGs.'
    )
    return parser.parse_args()


def compute_correlations(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute overall and per-crop Pearson correlations.

    Args:
        df (pd.DataFrame): DataFrame with 'crop', 'efficiency_t_per_ha', and anomaly columns.

    Returns:
        pd.DataFrame: Index 'metric', columns 'overall' and one per crop.
    """
    metrics = [c for c in df.columns if c.endswith('_anom')]
    crops = df['crop'].dropna().unique()
    summary = []
    for metric in metrics:
        temp = df[['crop', 'efficiency_t_per_ha', metric]].dropna()
        if temp.empty:
            continue
        try:
            overall, _ = pearsonr(temp[metric], temp['efficiency_t_per_ha'])
        except Exception:
            overall = np.nan
        per_crop = {}
        for crop in crops:
            sub = temp[temp['crop'] == crop]
            if len(sub) >= 2:
                try:
                    per_crop[crop] = pearsonr(sub[metric], sub['efficiency_t_per_ha'])[0]
                except Exception:
                    per_crop[crop] = np.nan
            else:
                per_crop[crop] = np.nan
        row = {'metric': metric, 'overall': overall}
        row.update(per_crop)
        summary.append(row)
    return pd.DataFrame(summary).set_index('metric')


def compute_regressions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fit an OLS regression (efficiency ~ anomaly) for each metric over all crops.

    Args:
        df (pd.DataFrame): DataFrame with 'efficiency_t_per_ha' and anomaly columns.

    Returns:
        pd.DataFrame: Index 'metric', columns 'slope', 'intercept', 'r2', 'p_value'.
    """
    metrics = [c for c in df.columns if c.endswith('_anom')]
    results = []
    for metric in metrics:
        temp = df[['efficiency_t_per_ha', metric]].dropna()
        if len(temp) < 2:
            continue
        X = sm.add_constant(temp[metric])
        y = temp['efficiency_t_per_ha']
        model = sm.OLS(y, X).fit()
        results.append({
            'metric': metric,
            'slope': model.params[metric],
            'intercept': model.params['const'],
            'r2': model.rsquared,
            'p_value': model.pvalues[metric]
        })
    return pd.DataFrame(results).set_index('metric')


def compute_regressions_per_crop(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fit an OLS regression per crop (efficiency ~ anomaly) for each metric.

    Args:
        df (pd.DataFrame): DataFrame with 'crop', 'efficiency_t_per_ha', and anomaly columns.

    Returns:
        pd.DataFrame: Columns ['crop','metric','slope','intercept','r2','p_value'].
    """
    metrics = [c for c in df.columns if c.endswith('_anom')]
    crops = df['crop'].dropna().unique()
    rows = []
    for metric in metrics:
        for crop in crops:
            sub = df[df['crop'] == crop][['efficiency_t_per_ha', metric]].dropna()
            if len(sub) < 2:
                continue
            X = sm.add_constant(sub[metric])
            y = sub['efficiency_t_per_ha']
            model = sm.OLS(y, X).fit()
            rows.append({
                'crop': crop,
                'metric': metric,
                'slope': model.params[metric],
                'intercept': model.params['const'],
                'r2': model.rsquared,
                'p_value': model.pvalues[metric]
            })
    return pd.DataFrame(rows)


def plot_scatter(df: pd.DataFrame, figures_dir: str) -> None:
    """
    Generate scatter plots with overall regression line for each metric.

    Args:
        df (pd.DataFrame): DataFrame with 'efficiency_t_per_ha' and anomaly columns.
        figures_dir (str): Directory to save plots.
    """
    os.makedirs(figures_dir, exist_ok=True)
    metrics = [c for c in df.columns if c.endswith('_anom')]
    for metric in metrics:
        temp = df[['efficiency_t_per_ha', metric]].dropna()
        if temp.empty:
            continue
        x = temp[metric]
        y = temp['efficiency_t_per_ha']
        plt.figure()
        plt.scatter(x, y)
        # overall regression line
        slope, intercept = np.polyfit(x, y, 1)
        x_vals = np.linspace(x.min(), x.max(), 100)
        plt.plot(x_vals, intercept + slope * x_vals, linestyle='--')
        plt.xlabel(metric)
        plt.ylabel('efficiency_t_per_ha')
        plt.title(f'Efficiency vs. {metric}')
        out_path = os.path.join(figures_dir, f'scatter_{metric}.png')
        plt.savefig(out_path, bbox_inches='tight')
        plt.close()


def main() -> None:
    """
    Main entry point for RQ1 analysis.
    """
    args = parse_args()
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

    try:
        df = pd.read_csv(args.input)
    except Exception as err:
        logging.error('Failed to read input file: %s', err)
        sys.exit(1)

    # Correlation summary
    try:
        logging.info('Computing correlations')
        corr_df = compute_correlations(df)
        corr_dir = os.path.dirname(args.corr) or '.'
        os.makedirs(corr_dir, exist_ok=True)
        corr_df.to_csv(args.corr)
    except Exception as err:
        logging.error('Error during correlation computation: %s', err)
        sys.exit(1)

    # Overall regressions
    try:
        logging.info('Computing overall regressions')
        reg_all_df = compute_regressions(df)
        reg_all_dir = os.path.dirname(args.reg_all) or '.'
        os.makedirs(reg_all_dir, exist_ok=True)
        reg_all_df.to_csv(args.reg_all)
    except Exception as err:
        logging.error('Error during overall regression computation: %s', err)
        sys.exit(1)

    # Per-crop regressions
    try:
        logging.info('Computing per-crop regressions')
        reg_crop_df = compute_regressions_per_crop(df)
        reg_crop_dir = os.path.dirname(args.reg_crop) or '.'
        os.makedirs(reg_crop_dir, exist_ok=True)
        reg_crop_df.to_csv(args.reg_crop, index=False)
    except Exception as err:
        logging.error('Error during per-crop regression computation: %s', err)
        sys.exit(1)

    # Scatter plots
    try:
        logging.info('Generating scatter plots to %s', args.figures)
        plot_scatter(df, args.figures)
    except Exception as err:
        logging.error('Error during plotting: %s', err)
        sys.exit(1)

    logging.info('RQ1 analysis completed successfully.')


if __name__ == '__main__':
    main()
