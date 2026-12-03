# ATMOS-V2: Solar-Autonomous Physics-Informed Edge Calibration & Conformal Air-Quality Forecasting

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Firmware ESP32](https://img.shields.io/badge/Firmware-ESP32%20FreeRTOS%20C%2B%2B-green.svg)](firmware/src/main.cpp)
[![Dataset US EPA](https://img.shields.io/badge/Dataset-US%20EPA%20AQS%20370630099-teal.svg)](data/README.md)

**ATMOS-V2** is a solar-autonomous edge-to-cloud $\mathrm{PM}_{2.5}$ instrumentation architecture combining:
1. **Deterministic Low-Power Edge Firmware (`firmware/`):** ESP32 FreeRTOS C++ firmware executing a 23.0 s active cycle per 60.0 s period ($15\text{ s}\times 265\text{ mA}$ pre-heat/fan + $5\text{ s}\times 280\text{ mA}$ optics read + $3\text{ s}\times 125\text{ mA}$ Wi-Fi TLS/MQTT + $37\text{ s}\times 0.015\text{ mA}$ deep sleep = **95.84 mA** mean current), automatically shifting to **180 s Eco-Mode (31.96 mA mean)** when $V_{\mathrm{bat}} < 3.65\text{ V}$ for $>72\text{ h}$ zero-solar overcast autonomy.
2. **Singularity-Free Physics-Informed Monotonic GBDT (`ml_pipeline/`):** Clamped Hänel hygroscopic growth factor ($\mathrm{RH}_{\mathrm{eff}} = \min(\mathrm{RH}, 98\%)$) + Magnus-Tetens dew-point depression + cyclic diurnal encoding, enforcing monotonic response to raw optical $\mathrm{PM}_{2.5}$ and exported deterministically as an **INT8 C++ header (`firmware/include/gbdt_model_int8.h`, 9.3 KB Flash)**.
3. **Leakage-Free Temporal Validation & Adaptive Conformal Forecasting:** Evaluated on the public **US EPA `sensortoolkit` Burdens Creek co-location dataset** (AQS `370630099`, Durham, NC, Aug 2019; 3 sensor nodes vs. Teledyne T640 FEM; $N = 2{,}122$ paired hourly samples; $\mathrm{RH} = 26.5\%\text{--}99.9\%$) using **4-day (96 h) Temporal Block Cross-Validation** and **Adaptive Conformal Inference (ACI)** over causal BiLSTM-LSTM forecasts (`t+1h..24h`).

---

## Key Empirical Results

- **Calibration (4-Day Temporal Block CV, $N = 2{,}122$):** Reduces raw sensor RMSE from **3.666 $\mu\mathrm{g/m}^3$** ($R^2 = -1.986$, Bias $= -3.283\ \mu\mathrm{g/m}^3$) to **1.390 $\mu\mathrm{g/m}^3$** ($R^2 = 0.571$, MAE $= 1.071\ \mu\mathrm{g/m}^3$, Bias $= +0.011\ \mu\mathrm{g/m}^3$) — a **62.1% RMSE reduction** (Wilcoxon $p = 1.02 \times 10^{-299}$ vs. raw).
- **High-Humidity Regime ($\mathrm{RH} > 85\%$, $N = 1{,}084$):** Reduces RMSE from **4.071 $\mu\mathrm{g/m}^3$** to **1.521 $\mu\mathrm{g/m}^3$** (-62.6%) without singular blow-up.
- **Cross-Node Transfer (Leave-One-Unit-Out):** $R^2 = 0.664$, $\mathrm{RMSE} = 1.229\ \mu\mathrm{g/m}^3$, $\mathrm{MAE} = 0.926\ \mu\mathrm{g/m}^3$.
- **INT8 On-Chip Parity (Unseen `RT03`):** Float32 $R^2 = 0.6331$ vs. INT8 $R^2 = 0.6316$, Float-vs-INT8 parity $\mathrm{MAE} = 0.0285\ \mu\mathrm{g/m}^3$.
- **Conformal Uncertainty (`t+1h..24h`):** Adaptive Conformal Inference achieves **94.8% (`t+1h`), 95.5% (`t+6h`), 94.0% (`t+12h`), and 96.3% (`t+24h`)** empirical coverage on the contiguous chronological holdout.

---

## Repository Structure

```text
├── data/
│   ├── raw/                                  # Verbatim US EPA sensortoolkit CSVs
│   ├── burdens_creek_hourly_colocated.csv    # Aligned 2,122-row hourly benchmark dataset
│   └── README.md                             # Dataset provenance, AQS site metadata & license
├── firmware/
│   ├── platformio.ini                        # ESP32-S3 / FreeRTOS build configuration
│   ├── CMakeLists.txt                        # Host unit-test build configuration
│   ├── include/gbdt_model_int8.h             # Deterministic INT8 GBDT (50 trees, 9.3 KB)
│   ├── src/main.cpp                          # Tickless 23s/60s & 180s Eco-Mode FreeRTOS firmware
│   └── test/test_gbdt_edge.cpp               # Monotonicity, RH-clamping & power-math unit tests
├── ml_pipeline/
│   ├── prepare_data.py                       # Reproducible US EPA data download & alignment
│   ├── train_calibrate_eval.py               # 4-day Temporal Block CV, LOUO, TreeSHAP & Wilcoxon
│   ├── export_int8_gbdt.py                   # Deterministic INT8 quantizer & parity verifier
│   └── forecast_bilstm.py                    # PyTorch BiLSTM-LSTM + ACI conformal intervals
├── figures/                                  # Publication-grade 300 DPI PNG figures (Figs. 1–9)
├── tables/                                   # Empirical CSV/JSON outputs & TABLES.md
├── make_arch_flow_figs.py                    # Generates Figs. 1, 6, 9
└── make_analytical_figs.py                   # Generates Figs. 2, 3, 4, 5, 7, 8 from tables/
```

---

## Reproducing the Pipeline

```bash
pip install numpy pandas scipy scikit-learn lightgbm xgboost torch matplotlib
python ml_pipeline/prepare_data.py
python ml_pipeline/train_calibrate_eval.py
python ml_pipeline/export_int8_gbdt.py
python ml_pipeline/forecast_bilstm.py
python make_analytical_figs.py
python make_arch_flow_figs.py
```

---

## Citation

```bibtex
@article{chandel2026atmosv2,
  title   = {ATMOS-V2: Solar-Autonomous Physics-Informed Edge Calibration and Adaptive Conformal Forecasting for Low-Cost Particulate Matter Instrumentation},
  author  = {Chandel, Vishal and Sehgal, Swapnil},
  journal = {Manuscript in preparation (IEEE Sensors Journal / Elsevier Measurement)},
  year    = {2026},
  url     = {https://github.com/Vishal442005/ATMOS-V2}
}
```
