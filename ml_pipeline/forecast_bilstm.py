"""ATMOS-V2 Causal BiLSTM-LSTM Forecasting + Adaptive Conformal Prediction (EnbPI/ACI)."""
import json
import os
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from scipy import stats

OOF_CSV = os.path.join("tables", "oof_calibration_predictions.csv")
TABLES_DIR = "tables"
HORIZONS = [1, 6, 12, 24]
LOOKBACK = 24


class CausalBiLSTMForecaster(nn.Module):
    def __init__(self, in_dim: int, hidden: int = 24, n_horizons: int = 4):
        super().__init__()
        self.lstm1 = nn.LSTM(in_dim, hidden, batch_first=True, bidirectional=True)
        self.drop = nn.Dropout(0.1)
        self.lstm2 = nn.LSTM(hidden * 2, hidden, batch_first=True)
        self.head = nn.Sequential(
            nn.Linear(hidden, 16),
            nn.ReLU(),
            nn.Linear(16, n_horizons),
        )

    def forward(self, x, anchor):
        out, _ = self.lstm1(x)
        out = self.drop(out)
        out, _ = self.lstm2(out)
        # Residual learning anchored at current calibrated PM2.5
        return anchor.unsqueeze(1) + self.head(out[:, -1, :])


def diebold_mariano(e1: np.ndarray, e2: np.ndarray, h: int = 1) -> float:
    """Two-sided Diebold-Mariano test on squared error differential d = e1^2 - e2^2."""
    d = e1**2 - e2**2
    n = len(d)
    d_mean = np.mean(d)
    # Newey-West HAC variance up to lag h-1
    gamma0 = np.var(d, ddof=1)
    var_d = gamma0
    for lag in range(1, min(h, n // 4)):
        cov = np.cov(d[lag:], d[:-lag])[0, 1]
        var_d += 2.0 * (1.0 - lag / h) * cov
    se = np.sqrt(max(var_d, 1e-12) / n)
    dm_stat = d_mean / se
    pval = 2.0 * (1.0 - stats.t.cdf(abs(dm_stat), df=n - 1))
    return float(pval)


def build_continuous_hourly_series() -> pd.DataFrame:
    df = pd.read_csv(OOF_CSV)
    df["dt_lst"] = pd.to_datetime(df["dt_lst"])
    # Aggregate the 3 co-located nodes to continuous hourly site series
    site = (
        df.groupby("dt_lst")
        .agg(
            pm_cal=("pred_LightGBM_Mono", "mean"),
            pm_ref=("ref_pm25", "mean"),
            temp_c=("temp_c", "mean"),
            rh_pct=("rh_pct", "mean"),
            hanel_gf=("hanel_gf", "mean"),
        )
        .reset_index()
        .sort_values("dt_lst")
    )
    full_idx = pd.date_range(site["dt_lst"].min(), site["dt_lst"].max(), freq="h")
    site = site.set_index("dt_lst").reindex(full_idx).interpolate(limit=4).dropna().reset_index()
    site = site.rename(columns={"index": "dt_lst"})
    hr = site["dt_lst"].dt.hour
    site["hour_sin"] = np.sin(2.0 * np.pi * hr / 24.0)
    site["hour_cos"] = np.cos(2.0 * np.pi * hr / 24.0)
    return site


def main():
    torch.manual_seed(42)
    np.random.seed(42)
    site = build_continuous_hourly_series()
    feat_cols = ["pm_cal", "temp_c", "rh_pct", "hanel_gf", "hour_sin", "hour_cos"]

    X_seq, Y_tgt, dt_list, base_pm = [], [], [], []
    vals = site[feat_cols].values
    y_series = site["pm_ref"].values
    dts = site["dt_lst"].values
    max_h = max(HORIZONS)

    for t in range(LOOKBACK, len(site) - max_h):
        X_seq.append(vals[t - LOOKBACK : t])
        Y_tgt.append([y_series[t + h - 1] for h in HORIZONS])
        dt_list.append(dts[t + 0])
        base_pm.append(vals[t - 1, 0])  # latest calibrated PM2.5

    X_seq = np.array(X_seq, dtype=np.float32)
    Y_tgt = np.array(Y_tgt, dtype=np.float32)
    base_pm = np.array(base_pm, dtype=np.float32)

    n_total = len(X_seq)
    n_tr = int(0.65 * n_total)
    n_cal = int(0.80 * n_total)

    # Strict chronological split (zero future leakage)
    scaler = StandardScaler()
    X_tr_flat = scaler.fit_transform(X_seq[:n_tr].reshape(-1, len(feat_cols)))
    X_tr = X_tr_flat.reshape(n_tr, LOOKBACK, len(feat_cols))
    X_cal = scaler.transform(X_seq[n_tr:n_cal].reshape(-1, len(feat_cols))).reshape(n_cal - n_tr, LOOKBACK, len(feat_cols))
    X_te = scaler.transform(X_seq[n_cal:].reshape(-1, len(feat_cols))).reshape(n_total - n_cal, LOOKBACK, len(feat_cols))

    Y_tr, Y_cal, Y_te = Y_tgt[:n_tr], Y_tgt[n_tr:n_cal], Y_tgt[n_cal:]

    # Train PyTorch Causal BiLSTM-LSTM (residual anchored at calibrated t)
    A_tr = torch.from_numpy(base_pm[:n_tr])
    A_cal = torch.from_numpy(base_pm[n_tr:n_cal])
    A_te = torch.from_numpy(base_pm[n_cal:])

    model = CausalBiLSTMForecaster(len(feat_cols), hidden=24, n_horizons=len(HORIZONS))
    opt = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-3)
    loss_fn = nn.SmoothL1Loss(beta=1.0)
    ds = TensorDataset(torch.from_numpy(X_tr), A_tr, torch.from_numpy(Y_tr))
    dl = DataLoader(ds, batch_size=32, shuffle=True)

    model.train()
    for _ in range(35):
        for bx, ba, by in dl:
            opt.zero_grad()
            loss = loss_fn(model(bx, ba), by)
            loss.backward()
            opt.step()

    model.eval()
    with torch.no_grad():
        pred_cal_lstm = model(torch.from_numpy(X_cal), A_cal).numpy()
        pred_te_lstm = model(torch.from_numpy(X_te), A_te).numpy()

    # Baselines: Persistence, Ridge-AR(24), RF
    X_tr_2d = X_tr.reshape(n_tr, -1)
    X_te_2d = X_te.reshape(n_total - n_cal, -1)

    pred_te_pers = np.repeat(base_pm[n_cal:, None], len(HORIZONS), axis=1)
    pred_te_ar = np.zeros_like(Y_te)
    pred_te_rf = np.zeros_like(Y_te)

    for j in range(len(HORIZONS)):
        ridge = Ridge(alpha=50.0).fit(X_tr_2d, Y_tr[:, j])
        pred_te_ar[:, j] = ridge.predict(X_te_2d)
        rf = RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42, n_jobs=1).fit(X_tr_2d, Y_tr[:, j])
        pred_te_rf[:, j] = rf.predict(X_te_2d)

    # Adaptive Conformal Prediction (ACI) for 95% intervals (alpha=0.05)
    alpha = 0.05
    gamma_aci = 0.05
    aci_lo = np.zeros_like(Y_te)
    aci_hi = np.zeros_like(Y_te)
    cov_rate = {}
    mean_width = {}

    rows_t3 = []
    for j, h in enumerate(HORIZONS):
        cal_res = np.abs(Y_cal[:, j] - pred_cal_lstm[:, j])
        alpha_t = alpha
        covered = []
        widths = []
        # Sliding conformal residual window initialized from calibration set
        hist_res = list(cal_res)
        for i in range(len(Y_te)):
            q = float(np.quantile(hist_res[-96:], np.clip(1.0 - alpha_t, 0.5, 0.995)))
            aci_lo[i, j] = max(0.0, pred_te_lstm[i, j] - q)
            aci_hi[i, j] = pred_te_lstm[i, j] + q
            err_i = abs(float(Y_te[i, j] - pred_te_lstm[i, j]))
            is_cov = 1.0 if err_i <= q else 0.0
            covered.append(is_cov)
            widths.append(aci_hi[i, j] - aci_lo[i, j])
            alpha_t = np.clip(alpha_t + gamma_aci * (alpha - (1.0 - is_cov)), 0.005, 0.25)
            hist_res.append(err_i)

        cov_rate[f"t+{h}h"] = float(np.mean(covered))
        mean_width[f"t+{h}h"] = float(np.mean(widths))

        for mname, mpred in [
            ("Persistence", pred_te_pers[:, j]),
            ("Ridge_AR24", pred_te_ar[:, j]),
            ("RF", pred_te_rf[:, j]),
            ("BiLSTM_LSTM", pred_te_lstm[:, j]),
        ]:
            rmse = float(np.sqrt(mean_squared_error(Y_te[:, j], mpred)))
            mae = float(mean_absolute_error(Y_te[:, j], mpred))
            r2 = float(r2_score(Y_te[:, j], mpred))
            dm_p = diebold_mariano(Y_te[:, j] - pred_te_lstm[:, j], Y_te[:, j] - mpred, h=h) if mname != "BiLSTM_LSTM" else 1.0
            rows_t3.append({
                "Horizon": f"t+{h}h",
                "Model": mname,
                "RMSE": rmse,
                "MAE": mae,
                "R2": r2,
                "DM_p_vs_BiLSTM": dm_p,
                "ACI_95_Cov": cov_rate[f"t+{h}h"] if mname == "BiLSTM_LSTM" else np.nan,
                "ACI_Width": mean_width[f"t+{h}h"] if mname == "BiLSTM_LSTM" else np.nan,
            })

    df_t3 = pd.DataFrame(rows_t3)
    df_t3.to_csv(os.path.join(TABLES_DIR, "table3_forecast_horizon_benchmark.csv"), index=False)

    # Save test predictions for plotting
    pred_df = pd.DataFrame({
        "dt_lst": dt_list[n_cal:],
        "y_true_1h": Y_te[:, 0],
        "pred_lstm_1h": pred_te_lstm[:, 0],
        "aci_lo_1h": aci_lo[:, 0],
        "aci_hi_1h": aci_hi[:, 0],
        "y_true_6h": Y_te[:, 1],
        "pred_lstm_6h": pred_te_lstm[:, 1],
        "y_true_24h": Y_te[:, 3],
        "pred_lstm_24h": pred_te_lstm[:, 3],
        "aci_lo_24h": aci_lo[:, 3],
        "aci_hi_24h": aci_hi[:, 3],
    })
    pred_df.to_csv(os.path.join(TABLES_DIR, "forecast_predictions.csv"), index=False)

    with open(os.path.join(TABLES_DIR, "forecast_results.json"), "w") as f:
        json.dump({
            "n_total_sequences": n_total,
            "n_train": n_tr,
            "n_cal": n_cal - n_tr,
            "n_test": n_total - n_cal,
            "aci_coverage": cov_rate,
            "aci_mean_width": mean_width,
            "benchmark": rows_t3,
        }, f, indent=2)

    print("=== Forecasting Benchmark (Contiguous Temporal Holdout) ===")
    print(df_t3.to_string(index=False))


if __name__ == "__main__":
    main()
