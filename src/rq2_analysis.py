"""
rq2_analysis.py

Analyze relationships between annual weather anomalies and protected-cover crop efficiency
for Brandenburg to address RQ2, including correlation and regression analysis (overall
and per-crop).

This script performs the following steps:

  1. Reads a merged CSV of protected-cover crop efficiency and region-specific weather anomalies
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
    python rq2_analysis.py \
        --input ../data/merged_protected_weather.csv \
        --corr ../results/corr/rq2/rq2_correlations.csv \
        --reg_all ../results/reg/rq2/rq2_regressions.csv \
        --reg_crop ../results/reg/rq2/rq2_regressions_by_crop.csv \
        --figures ../results/figures/rq2/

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
        description='Compute correlations and regressions for RQ2 (protected-cover)')
    parser.add_argument('--input', required=True,
                        help='Path to merged CSV for protected-cover RQ2 analysis')
    parser.add_argument('--corr', required=True,
                        help='Path to output CSV for correlation summary')
    parser.add_argument('--reg_all', required=True,
                        help='Path to output CSV for overall regression results')
    parser.add_argument('--reg_crop', required=True,
                        help='Path to output CSV for per-crop regression results')
    parser.add_argument('--figures', required=True,
                        help='Directory to save scatter plot PNGs')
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
    rows = []
    for metric in metrics:
        temp = df[['crop','efficiency_t_per_ha',metric]].dropna()
        if temp.empty:
            continue
        try:
            overall, _ = pearsonr(temp[metric], temp['efficiency_t_per_ha'])
        except:
            overall = np.nan
        per_crop = {}
        for crop in crops:
            sub = temp[temp['crop']==crop]
            if len(sub)>=2:
                try:
                    per_crop[crop]=pearsonr(sub[metric], sub['efficiency_t_per_ha'])[0]
                except:
                    per_crop[crop]=np.nan
            else:
                per_crop[crop]=np.nan
        row={'metric':metric,'overall':overall}
        row.update(per_crop)
        rows.append(row)
    return pd.DataFrame(rows).set_index('metric')


def compute_regressions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fit an OLS regression (efficiency ~ anomaly) for each metric over all crops.

    Args:
        df (pd.DataFrame): DataFrame with 'efficiency_t_per_ha' and anomaly columns.

    Returns:
        pd.DataFrame: Index 'metric', columns 'slope', 'intercept', 'r2', 'p_value'.
    """
    metrics=[c for c in df.columns if c.endswith('_anom')]
    rows=[]
    for metric in metrics:
        temp = df[['efficiency_t_per_ha',metric]].dropna()
        if len(temp)<2:
            continue
        X=sm.add_constant(temp[metric])
        y=temp['efficiency_t_per_ha']
        model=sm.OLS(y,X).fit()
        rows.append({
            'metric':metric,
            'slope':model.params[metric],
            'intercept':model.params['const'],
            'r2':model.rsquared,
            'p_value':model.pvalues[metric]
            })
    return pd.DataFrame(rows).set_index('metric')


def compute_regressions_per_crop(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fit an OLS regression per crop (efficiency ~ anomaly) for each metric.

    Args:
        df (pd.DataFrame): DataFrame with 'crop', 'efficiency_t_per_ha', and anomaly columns.

    Returns:
        pd.DataFrame: Columns ['crop','metric','slope','intercept','r2','p_value'].
    """
    metrics=[c for c in df.columns if c.endswith('_anom')]
    crops=df['crop'].dropna().unique()
    rows=[]
    for metric in metrics:
        for crop in crops:
            sub=df[df['crop']==crop][['efficiency_t_per_ha',metric]].dropna()
            if len(sub)<2:
                continue
            X=sm.add_constant(sub[metric])
            y=sub['efficiency_t_per_ha']
            model=sm.OLS(y,X).fit()
            rows.append({
                'crop':crop,'metric':metric,
                'slope':model.params[metric],'intercept':model.params['const'],
                'r2':model.rsquared,'p_value':model.pvalues[metric]
                })
    return pd.DataFrame(rows)


def plot_scatter(df: pd.DataFrame, fig_dir: str) -> None:
    """
    Generate scatter plots with overall regression line for each metric.

    Args:
        df (pd.DataFrame): DataFrame with 'efficiency_t_per_ha' and anomaly columns.
        figures_dir (str): Directory to save plots.
    """
    os.makedirs(fig_dir,exist_ok=True)
    metrics=[c for c in df.columns if c.endswith('_anom')]
    for m in metrics:
        temp=df[['efficiency_t_per_ha',m]].dropna()
        if temp.empty:
            continue
        x=temp[m]
        y=temp['efficiency_t_per_ha']
        plt.figure()
        plt.scatter(x,y)
        slope,inter= np.polyfit(x,y,1)
        xs=np.linspace(x.min(),x.max(),100)
        plt.plot(xs,inter+slope*xs,linestyle='--')
        plt.xlabel(m)
        plt.ylabel('efficiency_t_per_ha')
        plt.title(f'Efficiency vs. {m}')
        plt.savefig(os.path.join(fig_dir,f'scatter_{m}.png'),bbox_inches='tight')
        plt.close()


def main() -> None:
    """
    Main entry point for RQ1 analysis.
    """
    args=parse_args()
    logging.basicConfig(level=logging.INFO,format='%(levelname)s: %(message)s')
    try:
        df=pd.read_csv(args.input)
    except Exception as e:
        logging.error('Failed to read input: %s',e)
        sys.exit(1)

    # Correlation summary
    try:
        logging.info('Computing correlations')
        corr=compute_correlations(df)
        d=os.path.dirname(args.corr) or '.'
        os.makedirs(d,exist_ok=True)
        corr.to_csv(args.corr)
    except Exception as e:
        logging.error('Corr error: %s',e)
        sys.exit(1)

    # Overall regressions
    try:
        logging.info('Computing overall regressions')
        reg_all=compute_regressions(df)
        d=os.path.dirname(args.reg_all) or '.'
        os.makedirs(d,exist_ok=True)
        reg_all.to_csv(args.reg_all)
    except Exception as e:
        logging.error('Reg_all error: %s',e)
        sys.exit(1)

    # Per-crop regressions
    try:
        logging.info('Computing per-crop regressions')
        reg_crop=compute_regressions_per_crop(df)
        d=os.path.dirname(args.reg_crop) or '.'
        os.makedirs(d,exist_ok=True)
        reg_crop.to_csv(args.reg_crop,index=False)
    except Exception as e:
        logging.error('Reg_crop error: %s',e)
        sys.exit(1)

    # Scatter plots
    try:
        logging.info('Generating scatter plots')
        plot_scatter(df,args.figures)
    except Exception as e:
        logging.error('Plot error: %s',e)
        sys.exit(1)
    logging.info('RQ2 analysis completed successfully.')

if __name__=='__main__':
    main()
