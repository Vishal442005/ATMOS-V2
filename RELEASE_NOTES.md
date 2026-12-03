# ATMOS-V2 Release v2.0.0

## Highlights
- **Genuine Public Benchmark Dataset (`data/`):** Integrated the official US EPA `sensortoolkit` Burdens Creek co-location dataset (AQS `370630099`, Durham, NC, Aug 2019; 3 sensor nodes vs. Teledyne T640 FEM; $N = 2{,}122$ paired hourly observations; $\mathrm{RH} = 26.5\%\text{--}99.9\%$).
- **Leakage-Free Reproducible ML Pipeline (`ml_pipeline/`):**
  - Implemented 4-day (96 h) contiguous Temporal Block Cross-Validation with 2 h purge gaps and Leave-One-Unit-Out (LOUO) transfer evaluation.
  - Added singularity-free Hänel hygroscopic growth ($\mathrm{RH}_{\mathrm{eff}} = \min(\mathrm{RH}, 98\%)$), monotonic LightGBM/XGBoost (`RMSE: 3.666 -> 1.390 ug/m^3`, `-62.1%`), TreeSHAP attributions, and Wilcoxon signed-rank tests.
  - Exported deterministic INT8 GBDT C++ header (`9.3 KB` Flash, `0.0285 ug/m^3` Float32-vs-INT8 parity MAE).
  - Implemented PyTorch causal BiLSTM-LSTM multi-horizon forecasting (`t+1h..24h`) with Adaptive Conformal Inference (`94.0%–96.3%` empirical 95% coverage).
- **Real ESP32 FreeRTOS C++ Firmware (`firmware/`):** Added compilable `main.cpp`, `platformio.ini`, `CMakeLists.txt`, `gbdt_model_int8.h`, and `test_gbdt_edge.cpp` with mathematically consistent 23.0 s active / 60.0 s normal (`95.84 mA`) and 180.0 s Eco-Mode (`31.96 mA`) duty cycles.
- **Publication Assets (`figures/`, `tables/`, `README.md`):** Regenerated all 9 figures at 300 DPI directly from empirical pipeline outputs, updated `tables/TABLES.md`, corrected authorship/BibTeX metadata, and cleaned repository hygiene via `.gitignore`.
