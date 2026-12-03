# ATMOS-V2 Empirical Benchmark Tables

**Primary Dataset:** US EPA `sensortoolkit` Co-Location Campaign, Burdens Creek, Durham, NC (AQS Site `370630099`, Aug 1–31, 2019; 3 sensor nodes `RT01`–`RT03` vs. Teledyne API T640 FEM; $N = 2{,}122$ paired hourly samples; $\mathrm{PM}_{2.5} \in [3.3, 15.3]\ \mu\mathrm{g/m}^3$; $\mathrm{RH} \in [26.5\%, 99.9\%]$).  
**Validation Protocol:** Leakage-free 4-day (96 h) contiguous Temporal Block Cross-Validation with 2 h boundary purge gaps, plus Leave-One-Unit-Out (LOUO) cross-node transfer.

---

## Table I — Calibration Benchmark (4-Day Temporal Block CV, $N = 2{,}122$)

| Model | $R^2$ | RMSE ($\mu\mathrm{g/m}^3$) | MAE ($\mu\mathrm{g/m}^3$) | MAPE (%) | Bias ($\mu\mathrm{g/m}^3$) | Wilcoxon $p$ vs. Best |
|---|---:|---:|---:|---:|---:|---:|
| Raw Uncalibrated Sensor | -1.986 | 3.666 | 3.324 | 44.41 | -3.283 | $1.02 \times 10^{-299}$ |
| Multilinear Regression (MLR) | 0.569 | 1.392 | 1.084 | 14.28 | +0.026 | $0.265$ |
| Support Vector Regression (SVR-RBF) | 0.557 | 1.413 | 1.069 | 13.89 | -0.090 | $0.954$ |
| Random Forest (RF) | 0.526 | 1.461 | 1.121 | 14.58 | +0.001 | $3.02 \times 10^{-9}$ |
| Monotonic XGBoost (`monotone_constraints=(1,0,...)`) | 0.569 | 1.393 | **1.064** | 13.94 | -0.023 | $0.804$ |
| **ATMOS-V2 Monotonic LightGBM** | **0.571** | **1.390** | 1.071 | 14.07 | +0.011 | — |

- **Cross-Node Leave-One-Unit-Out (LOUO) LightGBM:** $R^2 = 0.664$, $\mathrm{RMSE} = 1.229\ \mu\mathrm{g/m}^3$, $\mathrm{MAE} = 0.926\ \mu\mathrm{g/m}^3$.
- **Unseen `RT03` INT8 Quantized Export (`gbdt_model_int8.h`, 9.3 KB Flash):** Float32 $R^2 = 0.6331$ vs. INT8 $R^2 = 0.6316$, Float-vs-INT8 parity $\mathrm{MAE} = 0.0285\ \mu\mathrm{g/m}^3$.

---

## Table II — Ambient Relative Humidity ($\mathrm{RH}$) Stratified Performance

| $\mathrm{RH}$ Regime | Samples ($N$) | Raw RMSE | Raw Bias | MLR RMSE | ATMOS-V2 RMSE | ATMOS-V2 MAE | ATMOS-V2 Bias |
|---|---:|---:|---:|---:|---:|---:|---:|
| $< 50\%$ | 342 | 3.769 | -3.545 | 1.301 | **1.266** | 1.069 | -0.133 |
| $50\text{--}70\%$ | 430 | 2.660 | -2.229 | 1.164 | **1.142** | 0.917 | +0.023 |
| $70\text{--}85\%$ | 266 | 3.162 | -2.714 | 1.400 | **1.354** | 1.051 | -0.058 |
| $> 85\%$ (Hygroscopic) | 1,084 | 4.071 | -3.759 | 1.498 | 1.521 | 1.137 | +0.068 |

---

## Table III — Multi-Horizon Forecasting & Adaptive Conformal Prediction (Contiguous Temporal Holdout)

| Horizon | Persistence RMSE | Ridge-AR(24) RMSE | RF RMSE | BiLSTM-LSTM RMSE | BiLSTM-LSTM MAE | ACI 95% Empirical Cov. | ACI Mean Width ($\mu\mathrm{g/m}^3$) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `t+1h` | **0.819** | 1.601 | 0.869 | 0.948 | 0.768 | **94.8%** | 3.81 |
| `t+6h` | **1.380** | 1.791 | 2.188 | 1.952 | 1.600 | **95.5%** | 6.70 |
| `t+12h` | **1.610** | 2.300 | 2.210 | 2.110 | 1.737 | **94.0%** | 7.71 |
| `t+24h` | **1.245** | 2.169 | 2.774 | 2.891 | 2.695 | **96.3%** | 8.42 |
