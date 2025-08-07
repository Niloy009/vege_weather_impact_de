# Project: The Impact of Weather on Outdoor and Protected Vegetable Cultivation in Brandenburg (2010–2024)

This project is part of the course **"Research Software Engineering (RSE)"**, taught by **Prof. Dr. Anna-Lena Lamprecht** at the University of Potsdam. <br>

A reproducible complete data pipeline and analysis exploring the relationship between vegetable crop yields (outdoor vs. protected cultivation) and weather anomalies in Brandenburg. It uses Snakemake to orchestrate preprocessing, efficiency computation, anomaly calculation, top-crop identification, correlation/regression analysis, and trend detection. Comprehensive pytest suites ensure correctness, while Conda and pip install files simplify environment setup.

This study aims to investigate how weather variability affects vegetable production efficiency in Brandenburg, comparing outdoor and protected cultivation systems. Specifically, we address the following research questions:  

### Research Questions  

1. **Outdoor Efficiency Influence (RQ1):**  
   - How do inter-annual anomalies in temperature, precipitation, and sunshine hours influence the production efficiency (tonnes per hectare) of the five most efficient outdoor vegetable crops in Brandenburg between 2010 and 2024?  

2. **Protected Efficiency Comparison (RQ2):**  
   - How do inter‐annual anomalies in temperature, precipitation, and sunshine hours influence the production efficiency (tonnes per hectare) of the five most efficient under-protective-cover vegetable crops in Brandenburg between 2010 and 2024?  

3. **Temporal Trends in Outdoor Production (RQ3):**  
   - How have the cultivated area (ha) and harvesting efficiency (t/ha) of the top five outdoor vegetables in each German state trended—increasing, stable, or declining—from 2010 to 2024?  

> **Disclaimer:** This project is intended for academic and educational purposes only; we are not domain experts, and the results reflect historical patterns without offering predictive agricultural or climate advice. All datasets used are publicly available from official sources.

---

## 📋 Table of Contents

- [Features](#-features)
- [Data](#-data)
- [Project Structure](#-project-structure)
- [Documentation](#-documentation)
- [Key Findings](#-key-findings)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#️-usage)
- [Demo Results](#-demo-results)
- [Citation](#-citation)
- [Contributing](#-contributing)
- [Code of Conduct](#-code-of-conduct)
- [License](#-license)

---

## 🚀 Features

1. **Data Preprocessing**:
   - Cleans and standardizes raw vegetable yield data (`vegetable_data_preprocess.py`).
   - Aggregates multi-year regional weather readings (`weather_data_preprocess.py`).
2. **Efficiency Calculation**:
   - Computes yield efficiency (tons per hectare) for outdoor and protected scenarios (`compute_efficiency.py`).
3. **Anomaly Detection**:
   - Calculates annual weather anomalies (rainfall, sunshine hours, temperature) (`weather_anomaly_calculation.py`).
4. **Top-Crop Identification**:
   - Selects the top-5 highest-efficiency crops per region (`identify_top_crops.py`).
5. **Statistical Analysis**:
   - Correlation and regression analyses with scatterplots for RQ1/RQ2 (`rq1_analysis.py`, `rq2_analysis.py`).
6. **Trend Analysis**:
   - State-level yearly trend detection and visualization (`trend_analysis.py`).
7. **Workflow Orchestration**:
   - End-to-end pipeline managed by Snakemake using `Snakefile` and `config.yaml`.
8. **Testing & Quality**:
   - Comprehensive pytest suite covering all modules under `/tests`.

---
## 📊 Data

This project uses two types of data: weather data from the German Weather Service (DWD) and vegetable cultivation data from the German Federal Statistical Office (Destatis).

### Weather Data Sources
- **Sunshine Hours**:  
  [`regional_averages_sd_year.txt`](https://opendata.dwd.de/climate_environment/CDC/regional_averages_DE/annual/sunshine_duration/regional_averages_sd_year.txt)  
  Annual regional averages of sunshine duration (hours) for German states.

- **Precipitation**:  
  [`regional_averages_rr_year.txt`](https://opendata.dwd.de/climate_environment/CDC/regional_averages_DE/annual/precipitation/regional_averages_rr_year.txt)  
  Annual regional averages of precipitation (mm) for German states.

- **Temperature**:  
  [`regional_averages_tm_year.txt`](https://opendata.dwd.de/climate_environment/CDC/regional_averages_DE/annual/air_temperature_mean/regional_averages_tm_year.txt)  
  Annual regional averages of mean air temperature (°C) for German states.

### Vegetable Cultivation Data
- **Outdoor Cultivation (2010-2024)**:  
  [GENESIS Table 41215-0011](https://www-genesis.destatis.de/datenbank/online/statistic/41215/table/41215-0011)  
  Regional data on vegetable production (tonnes) and cultivated area (hectares) for outdoor cultivation.

- **Protected Cultivation (2010-2024)**:  
  [GENESIS Table 41215-0012](https://www-genesis.destatis.de/datenbank/online/statistic/41215/table/41215-0012)  
  Regional data on vegetable production (tonnes) and cultivated area (hectares) for protected cultivation.

### Preprocessed Data
The raw data files should be placed in the `data/` directory with these filenames:
- `regional_averages_sun_h.xlsx` (sunshine hours)
- `regional_averages_rain_mm.xlsx` (precipitation)
- `regional_averages_temp_C.xlsx` (temperature)
- `vegetable_growing_outdoor_regional.xlsx` (outdoor cultivation)
- `vegetable_growing_protected_regional.xlsx` (protected cultivation)

---

## 📁 Project Structure

```bash
project_root/
├── CITATION.cff
├── CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── docs/                    # Additional project documentation and diagrams
│   ├── requirements.md      # Detailed requirements and research questions
│   ├── Preprocessing_Cleaning_UML.png
│   ├── Efficiency_Top-5_Selection_UML.png
│   ├── Overall_UML.png
│   ├── Rq1_Analysis_UML.png
│   ├── Rq2_Analysis_UML.png
│   └── Rq3_Analysis_UML.png
├── data/                    # Raw Excel data
│   ├── regional_averages_rain_mm.xlsx
│   ├── regional_averages_sun_h.xlsx
│   ├── regional_averages_temp_C.xlsx
│   ├── vegetable_growing_outdoor_regional.xlsx
│   └── vegetable_growing_protected_regional.xlsx
├── environment.yml          # Conda environment spec
├── requirements.txt         # pip-only dependencies
├── workflow/                # Snakemake pipeline and config
│   ├── config.yaml
│   └── Snakefile
├── src/                     # Analysis modules
│   ├── __init__.py
│   ├── vegetable_data_preprocess.py
│   ├── weather_data_preprocess.py
│   ├── compute_efficiency.py
│   ├── identify_top_crops.py
│   ├── weather_anomaly_calculation.py
│   ├── data_process_rq1_outdoor.py
│   ├── data_process_rq2_protected.py
│   ├── rq1_analysis.py
│   ├── rq2_analysis.py
│   └── trend_analysis.py

```
---
## 📄 Documentation

All project requirements, detailed research questions, UML diagrams, and workflow inventories are documented in `docs/requirements.md`. For the full problem statement, component implementation table, and design diagrams, see:

- [Project Requirements & Research Questions](docs/requirements.md)

---

## 💡 Key Findings

This section summarizes the main outcomes of the analysis regarding the impact of weather on vegetable yields and temporal trends.

### 🔍 RQ1 Findings: Outdoor Crop Efficiency vs. Weather (2010–2024)

- **Top crops analyzed**: Pickling cucumbers, red/white cabbage, carrots, and cucumbers.

- **Rainfall anomalies** generally increase efficiency:
  - Pickling cucumbers: slope = **+0.032 t/ha per mm**, R² = 0.16, p = 0.14
  - White cabbage: slope = **+0.057**, R² = 0.07
  - Red cabbage: negative slope (–0.041), R² = 0.13

- **Temperature anomalies** reduce efficiency for most crops:
  - White cabbage: slope = **–12.51 t/ha per °C**, R² = 0.25, p = 0.07
  - Cucumbers: slope = –2.34
  - Carrots show a **positive slope** = **+3.46**, R² = 0.06

- **Sunshine anomalies** have weak or crop-specific effects:
  - White cabbage: slope = –0.053, R² = 0.16
  - Pickling cucumbers: slope = –0.009, R² = 0.03
  - No p-values below 0.05

- **Overall regression (all crops combined)**:
  - Temperature anomaly: slope = **–2.72**, R² = 0.022, p = 0.18
  - Rain anomaly: slope = +0.01, R² = 0.004
  - Sunshine anomaly: slope = –0.012, R² = 0.016

📌 **Conclusion**:  
Temperature increases tend to reduce efficiency, especially for white cabbage, while rainfall may improve yields for certain crops like pickling cucumbers. However, most overall relationships are **not statistically significant** (p > 0.05), reinforcing the need for **crop-level analysis**.
### 🔍 RQ2 Findings: Protected Crop Efficiency vs. Weather (2010–2024)

- **Top crops analyzed**: Butterhead lettuce, peppers, cucumbers, tomatoes, and other vegetables.

- **Temperature anomalies** strongly increase efficiency:
  - Other vegetables: slope = **+54.85 t/ha per °C**, R² = 0.30, p = 0.08
  - Butterhead lettuce: slope = **+2.75**, R² = 0.25, p = 0.09
  - Peppers: slope = **+41.60**, R² = 0.15
  - All p-values > 0.05, but trends are positive and moderately strong

- **Rainfall anomalies** mostly reduce efficiency:
  - Tomatoes: slope = **–0.24 t/ha per mm**, R² = 0.19, p = 0.14
  - Cucumbers: slope = **–0.15**, R² = 0.02
  - Peppers: slope = **–0.11**, R² = 0.01

- **Sunshine anomalies** show crop-specific benefits:
  - Cucumbers: slope = **+0.21 t/ha per hour**, R² = 0.13
  - Peppers: slope = **+0.13**, R² = 0.07
  - Butterhead lettuce: no effect (slope ≈ 0)

- **Overall regression (all crops combined)**:
  - Temperature anomaly: slope = **+29.23**, R² = 0.016, p = 0.33
  - Rain anomaly: slope = **–0.11**, R² = 0.004
  - Sunshine anomaly: slope = **+0.12**, R² = 0.015

📌 **Conclusion**:  
Protected crops show clear benefits from **temperature increases**, especially for lettuce and mixed vegetables. While **rainfall tends to reduce efficiency**, sunshine is a mild positive factor for certain crops. Despite weak p-values, the **direction and magnitude of effects** suggest protective systems help crops take advantage of warmer and sunnier years.




### RQ3 Trends: Nationwide Outdoor Production Trends (2010–2024)

- **Cultivated Area Trends**  
  - Out of 16 German states, **8 states** showed an **increasing trend** in total cultivated area for top-5 outdoor vegetables, while **6 states declined** and **2 remained stable**.  
  - Notably, **Bayern** and **Brandenburg** experienced significant **land expansion**, yet this was **not matched by efficiency improvements**, suggesting external limitations such as climate stress.

- **Efficiency Trends**  
  - **Efficiency increased** in only **6 states**, while **7 states showed declines**, and **2 lacked sufficient data**.  
  - This divergence reveals that **more land does not necessarily translate into more output per hectare**, likely due to weather variability, soil limitations, or input constraints.



## 🔧 Installation

You can set up the environment either with **Conda** or **pip**.

### Conda (Recommended)

```bash
conda env create -f environment.yml
conda activate vege
```
### pip / virtualenv

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## ⚙️ Configuration

Edit `workflow/config.yaml` to set:

- Paths to raw Excel/CSV data files
- Year range (`start_year`, `end_year`)
- Output directories for cleaned data, results, and figures

The Snakefile parses `workflow/config.yaml` to run each rule appropriately.

---

## 🏃‍♀️ Usage

Run the full pipeline with:

```bash
snakemake --snakefile workflow/Snakefile --configfile workflow/config.yaml --cores 4  
```
### 🧹 Cleaning Up Generated Files

To delete all intermediate and result files produced by the pipeline (e.g., cleaned data, merged files, analysis results, figures), you can use the `clean_all` rule:

```bash
snakemake clean_all --snakefile workflow/Snakefile --configfile workflow/config.yaml --cores 4
```


---
## 📦 Demo Results

The `demo_results/` folder contains precomputed results for all three research questions (RQ1–RQ3). This serves as a reference for expected output formats and allows users to explore the full pipeline’s results without re-execution.

#### 🔍 RQ1 & RQ2: Correlation and Regression

- **Correlation Summaries**  
  - `corr/rq1/rq1_corr_summary.csv`: Correlations between outdoor crop efficiency and weather anomalies  
  - `corr/rq2/rq2_corr_summary.csv`: Correlations for protected-cover crops

- **Regression Results**  
  - `reg/rq1/req1_regression_all.csv`, `reg/rq1/req1_regression_crop.csv`: Outdoor overall and per-crop regression stats  
  - `reg/rq2/rq2_regression_all.csv`, `reg/rq2/rq2_regression_crop.csv`: Protected-cover regression stats

- **Figures**  
  - `figures/rq1/*.png`: Outdoor scatter plots (e.g., `scatter_Brandenburg_temp_C_anom.png`)  
  - `figures/rq2/*.png`: Protected-cover scatter plots

---

#### 📈 RQ3: Trend Analysis

- **Annual Aggregates**  
  - `trends/aggregated/aggregated_<state>.csv`: Annual `total_area` and `mean_efficiency` per state (e.g., `aggregated_Brandenburg.csv`) 

- **Trend Classification**  
  - `trends/results/rq3_trends_<state>.csv`: Linear trend slope and classification (`increasing`, `declining`, `stable`)  (e.g., `rq3_trends_Brandenburg.csv`)

- **Trend Figures**  
  - `trends/figures/<state>/`:  
    - `mean_efficiency_trend.png`  
    - `total_area_trend.png`  

---

#### 🧪 Demo Data

- `demo_data/cleaned_vegetable_outdoor.csv`  
- `demo_data/vegetables_efficiency_protected.csv`  
- `demo_data/weather_anomalies_annual.csv`  
- `demo_data/top5_outdoor_Brandenburg.csv`  
- `demo_data/top5_protected_Brandenburg.csv`  
- `demo_data/merged_outdoor_weather.csv`  
- `demo_data/merged_protected_weather.csv`  
- *(...and more)*

These files represent intermediate and final datasets for Brandenburg, used in the full pipeline.
**N.B.: These datasets will be in the `data` folder after running the pipeline**



📁 This folder is especially helpful if you want to:
- Explore result formats before running the pipeline
- Use figures and tables for reporting or presentation
- Validate your own output against expected results

---


## 📚 Citation

Please cite this work using the metadata in [CITATION.cff](CITATION.cff).

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to get involved.

---

## 🛡 Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CONDUCT.md). Please read it for details.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
