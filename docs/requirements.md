# Requirements

## Project: The Impact of Weather on Outdoor and Protected Vegetable Cultivation in Brandenburg (2010–2024)

### 1. Research Questions

1. **Outdoor Efficiency Influence (RQ1):**  
   - How do inter-annual anomalies in temperature, precipitation, and sunshine hours influence the production efficiency (tonnes per hectare) of the five most efficient outdoor vegetable crops in Brandenburg between 2010 and 2024?

2. **Protected Efficiency Comparison (RQ2):**  
   - How do inter‐annual anomalies in temperature, precipitation, and sunshine hours influence the production efficiency (tonnes per hectare) of the five most efficient under-protective-cover vegetable crops in Brandenburg between 2010 and 2024?

3. **Temporal Trends in Outdoor Production (RQ3):**  
   - How have the cultivated area (ha) and harvesting efficiency (t/ha) of the top five outdoor vegetables in each German state trended—increasing, stable, or declining—from 2010 to 2024?

---

## 2. UML Activity Diagrams

### 2.1 Overall Workflow

<p align="center">
   <img src="Overall_UML.png" alt="Overall Workflow UML" height="900px" width="70%">
</p>

### 2.2 Data Preprocessing

<p align="center">
  <img src="Preprocess_vegetables_UML.png" alt="Vegetable Preprocessing UML" height="900px" width="45%" style="display:inline-block; margin-right: 10px;">
  <img src="Preprocess_weather_UML.png" alt="Weather Preprocessing UML" height="900px" width="45%" style="display:inline-block;">
</p>

### 2.3 Efficiency, Top-5 Crop Identification & Compute Weather Annomalies

<p align="center">
  <img src="Compute_Efficiency_UML.png" alt="Efficiency Computation UML" height="900px" width="30%" style="display:inline-block; margin-right: 10px;">
  <img src="Identify_top_crops_UML.png" alt="Top-5 Outdoor / Protected Selection UML" height="900px" width="30%" style="display:inline-block; margin-right: 10px;">
  <img src="Weather_annomalies_UML.png" alt="Compute Weather Annomalies UML" height="900px" width="30%" style="display:inline-block;">
</p>

### 2.4 RQ1: Outdoor Efficiency vs. Weather

<p align="center">
   <img src="Rq1_Analysis_UML.png" alt="RQ1 Analysis UML" height="900px" width="70%">
</p>

### 2.5 RQ2: Protected Efficiency vs. Weather

<p align="center">
   <img src="Rq2_Analysis_UML.png" alt="RQ2 Analysis UML" height="900px" width="70%">
</p>

### 2.6 RQ3: Temporal Trends in Outdoor Production

<p align="center">
   <img src="Rq3_Analysis_UML.png" alt="RQ3 Analysis UML" height="900px" width="60%">
</p>

---

## 3. Component Implementation Inventory

| Abstract Workflow Node (Operation)                           | Input(s)                                                                                    | Output(s)                                | Implementation                          |
|--------------------------------------------------------------|---------------------------------------------------------------------------------------------|------------------------------------------|-----------------------------------------|
| Vegetable Data Preprocessing               | `data/vegetable_growing_outdoor_regional_02.xlsx` or `data/vegetable_growing_under_protactive_cover_regional_03.xlsx`                            | `data/cleaned_vegetables_outdoor.csv` or `data/cleaned_vegetables_protected.csv`                         | `src/vegetable_data_preprocess.py`                  |
| Weather Data Preprocessing (2010-2024)                 |         `data/regional_averages_rain_mm.xlsx`<br> `data/regional_averages_sun_h.xlsx`<br> `data/regional_averages_temp_C.xlsx`                                   | `data/cleaned_weather_combined_2010_2024.csv`                            | `src/weather_data_preprocess.py`                    |
| Compute Efficiency (Outdoor)                                 | `data/cleaned_vegetables_outdoor.csv`                                         | `data/vegetables_efficiency_outdoor.csv`     | `src/compute_efficiency.py`             |
| Compute Efficiency (Protected)                               | `data/cleaned_vegetables_protected.csv`                           | `data/vegetables_efficiency_protected.csv`    | `src/compute_efficiency.py`             |
| Identify Top-5 Crops (Outdoor)                              | `data/vegetables_efficiency_outdoor.csv`                                                        | `data/top5_outdoor_brandenburg.csv`           | `src/identify_top_crops.py`             |
| Identify Top-5 Crops (Protected)                            | `data/vegetables_efficiency_protected.csv`                                                      | `data/top5_protected_brandenburg.csv`         | `src/identify_top_crops.py`             |
| Calculate Annual Weather Anomalies                           | `data/cleaned_weather_combined_2010_2024.csv`                                                    | `data/weather_anomalies_annual.csv`           | `src/weather_anomaly_calculation.py`    |
| Merge Outdoor Top-5 with Weather Anomalies                   | `data/top5_outdoor_brandenburg.csv`, `data/weather_anomalies_annual.csv`                              | `data/merged_outdoor_weather.csv`             | `src/data_process_rq1_outdoor.py`                |
| Merge Protected Top-5 with Weather Anomalies                 | `data/top5_protected_brandenburg.csv`, `data/weather_anomalies_annual.csv`                            | `data/merged_protected_weather.csv`           | `src/data_process_rq2_protected.py`              |
| Generate Outdoor Scatterplots, Correlations & Run Regression Model                 | `data/merged_outdoor_weather.csv`                                                               | PNGs in `results/figures/rq1/`  <br>Correlations in `results/corr/rq1/` <br>Regression in `results/reg/rq1/`                 | `src/rq1_analysis.py`                |
| Generate Protected Scatterplots, Correlations & Run Regression Model              | `data/merged_protected_weather.csv`                                                             | PNGs in `results/figures/rq2/`  <br>Correlations in `results/corr/rq2/` <br>Regression in `results/reg/rq2/`                   | `src/rq2_analysis.py`              |
| State‐level annual trend analysis (Outdoor)                 | `data/cleaned_vegetables_outdoor.csv`         | - `results/aggregated_trends/aggregated_<state>.csv` <br> - `results/rq3_trends_<state>.csv` <br>- `results/figures/rq3/<state>/*.png`                | `src/trend_analysis.py`                 |

---

## 4. Non-functional Requirements

- **Modularity:** Each analysis step is a standalone CLI script with clear `--input`/`--output` flags.  
- **Reproducibility:** Code under version control; include unit and integration tests.  
- **Installability:** Dependencies declared in `requirements.txt`; environment setup via `pip install -r requirements.txt`.  
- **Documentation:** All scripts implement `--help`; usage examples in `README.md`.  
- **Performance:** Each step able to handle up to 100k rows within 2 minutes.  
- **Robustness:** Scripts exit non-zero on failure and emit clear stderr messages.  
- **Extensibility:** Support adding new states, crops, or weather variables via config or flags.  

