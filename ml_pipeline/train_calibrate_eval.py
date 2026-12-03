"""ATMOS-V2 Calibration Pipeline: Temporal Block CV, Monotonic GBDT, TreeSHAP & Wilcoxon Tests."""
import json
import os
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.svm import SVR
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import lightgbm as lgb
import xgboost as xgb

DATA_CSV = os.path.join("data", "burdens_creek_hourly_colocated.csv")
TABLES_DIR = "tables"


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["dt_lst"] = pd.to_datetime(out["dt_lst"])
    out["rh_eff"] = np.clip(out["rh_pct"], 1.0, 98.0)
    out["hanel_gf"] = 1.0 / (1.0 - out["rh_eff"] / 100.0)
    # Magnus-Tetens dew-point depression
    gamma = np.log(out["rh_eff"] / 100.0) + (17.625 * out["temp_c"]) / (243.04 + out["temp_c"])
    dew_c = (243.04 * gamma) / (17.625 - gamma)
    out["dewpoint_dep"] = out["temp_c"] - dew_c
    hour = out["dt_lst"].dt.hour + out["dt_lst"].dt.minute / 60.0
    out["hour_sin"] = np.sin(2.0 * np.pi * hour / 24.0)
    out["hour_cos"] = np.cos(2.0 * np.pi * hour / 24.0)
    # 4-day (96-hour) contiguous temporal block index
    t0 = out["dt_lst"].min()
    out["block_4d"] = ((out["dt_lst"] - t0).dt.total_seconds() // (96 * 3600)).astype(int)
    return out


FEATURES = [
    "raw_pm25",
    "hanel_gf",
    "rh_eff",
    "temp_c",
    "dewpoint_dep",
    "hour_sin",
    "hour_cos",
]


def calc_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    r2 = float(r2_score(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    mae = float(mean_absolute_error(y_true, y_pred))
    mape = float(np.mean(np.abs((y_true - y_pred) / np.maximum(y_true, 1.0))) * 100.0)
    bias = float(np.mean(y_pred - y_true))
    return {"R2": r2, "RMSE": rmse, "MAE": mae, "MAPE": mape, "Bias": bias}


def build_models():
    return {
        "MLR": lambda: LinearRegression(),
        "SVR": lambda: make_pipeline(StandardScaler(), SVR(C=5.0, epsilon=0.2, gamma="scale")),
        "RF": lambda: RandomForestRegressor(n_estimators=150, max_depth=8, min_samples_leaf=5, random_state=42, n_jobs=-1),
        "LightGBM_Mono": lambda: lgb.LGBMRegressor(
            n_estimators=120,
            max_depth=5,
            num_leaves=20,
            learning_rate=0.05,
            min_child_samples=15,
            subsample=0.85,
            colsample_bytree=0.9,
            monotone_constraints=[1, 0, 0, 0, 0, 0, 0],
            random_state=42,
            verbose=-1,
        ),
        "XGBoost_Mono": lambda: xgb.XGBRegressor(
            n_estimators=100,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.85,
            colsample_bytree=0.9,
            monotone_constraints=(1, 0, 0, 0, 0, 0, 0),
            random_state=42,
            n_jobs=-1,
        ),
    }


def run_temporal_block_cv(df: pd.DataFrame):
    blocks = sorted(df["block_4d"].unique())
    models = build_models()
    oof = {name: np.zeros(len(df)) for name in models}
    X = df[FEATURES].values
    y = df["ref_pm25"].values

    for b in blocks:
        test_mask = (df["block_4d"] == b).values
        # 2-hour purge gap around test block boundaries to eliminate lag autocorrelation
        b_min = df.loc[test_mask, "dt_lst"].min()
        b_max = df.loc[test_mask, "dt_lst"].max()
        purge_mask = (df["dt_lst"] >= b_min - pd.Timedelta(hours=2)) & (
            df["dt_lst"] <= b_max + pd.Timedelta(hours=2)
        )
        train_mask = (~test_mask) & (~purge_mask.values)
        for name, factory in models.items():
            m = factory()
            m.fit(X[train_mask], y[train_mask])
            oof[name][test_mask] = m.predict(X[test_mask])

    return oof


def run_louo_cv(df: pd.DataFrame):
    X = df[FEATURES].values
    y = df["ref_pm25"].values
    oof_lgb = np.zeros(len(df))
    for u in df["unit_id"].unique():
        te = (df["unit_id"] == u).values
        tr = ~te
        m = build_models()["LightGBM_Mono"]()
        m.fit(X[tr], y[tr])
        oof_lgb[te] = m.predict(X[te])
    return calc_metrics(y, oof_lgb)


def main():
    os.makedirs(TABLES_DIR, exist_ok=True)
    df = engineer_features(pd.read_csv(DATA_CSV))
    y = df["ref_pm25"].values

    oof = run_temporal_block_cv(df)
    oof["Raw"] = df["raw_pm25"].values

    summary = {}
    rows_t1 = []
    best_model = "LightGBM_Mono"
    err_best = np.abs(y - oof[best_model])

    for name in ["Raw", "MLR", "SVR", "RF", "XGBoost_Mono", "LightGBM_Mono"]:
        m = calc_metrics(y, oof[name])
        err_other = np.abs(y - oof[name])
        if name != best_model:
            _, pval = stats.wilcoxon(err_best, err_other, alternative="less")
            m["wilcoxon_p_vs_best"] = float(pval)
        else:
            m["wilcoxon_p_vs_best"] = 1.0
        summary[name] = m
        rows_t1.append({"Model": name, **m})

    pd.DataFrame(rows_t1).to_csv(os.path.join(TABLES_DIR, "table1_calibration_benchmark.csv"), index=False)

    # RH Regime Breakdown
    bins = [(0, 50, "<50%"), (50, 70, "50-70%"), (70, 85, "70-85%"), (85, 105, ">85%")]
    rows_t2 = []
    for lo, hi, label in bins:
        mask = (df["rh_pct"] >= lo) & (df["rh_pct"] < hi)
        if mask.sum() == 0:
            continue
        m_raw = calc_metrics(y[mask], oof["Raw"][mask])
        m_mlr = calc_metrics(y[mask], oof["MLR"][mask])
        m_lgb = calc_metrics(y[mask], oof["LightGBM_Mono"][mask])
        rows_t2.append({
            "RH_Bin": label,
            "N": int(mask.sum()),
            "Raw_RMSE": m_raw["RMSE"],
            "Raw_Bias": m_raw["Bias"],
            "MLR_RMSE": m_mlr["RMSE"],
            "LGBM_RMSE": m_lgb["RMSE"],
            "LGBM_MAE": m_lgb["MAE"],
            "LGBM_Bias": m_lgb["Bias"],
        })
    pd.DataFrame(rows_t2).to_csv(os.path.join(TABLES_DIR, "table2_rh_regime_breakdown.csv"), index=False)

    # Bland-Altman & Residual Diagnostics for LightGBM_Mono
    resid = oof[best_model] - y
    ba_mean = float(np.mean(resid))
    ba_sd = float(np.std(resid, ddof=1))

    # Exact TreeSHAP via XGBoost pred_contribs on full dataset
    xgb_full = build_models()["XGBoost_Mono"]()
    xgb_full.fit(df[FEATURES].values, y)
    contribs = xgb_full.get_booster().predict(xgb.DMatrix(df[FEATURES].values), pred_contribs=True)
    shap_abs = np.mean(np.abs(contribs[:, :-1]), axis=0)
    shap_dict = {feat: float(val) for feat, val in zip(FEATURES, shap_abs)}

    # Leave-One-Unit-Out
    louo = run_louo_cv(df)

    # Save OOF dataframe for figures
    out_df = df[["dt_lst", "unit_id", "raw_pm25", "ref_pm25", "temp_c", "rh_pct", "rh_eff", "hanel_gf", "block_4d"]].copy()
    for name, preds in oof.items():
        out_df[f"pred_{name}"] = preds
    out_df.to_csv(os.path.join(TABLES_DIR, "oof_calibration_predictions.csv"), index=False)

    results = {
        "dataset": "US EPA sensortoolkit Burdens Creek (AQS 370630099, Durham NC, Aug 2019)",
        "n_total": int(len(df)),
        "units": sorted(df["unit_id"].unique().tolist()),
        "n_blocks_4d": int(df["block_4d"].nunique()),
        "temporal_block_cv": summary,
        "leave_one_unit_out_lgbm": louo,
        "bland_altman_lgbm": {"mean_bias": ba_mean, "sd": ba_sd, "loa_upper": ba_mean + 1.96 * ba_sd, "loa_lower": ba_mean - 1.96 * ba_sd},
        "treeshap_mean_abs": shap_dict,
    }
    with open(os.path.join(TABLES_DIR, "calibration_results.json"), "w") as f:
        json.dump(results, f, indent=2)

    print("=== 4-Day Temporal Block CV Summary ===")
    print(pd.DataFrame(rows_t1).to_string(index=False))
    print("\n=== RH Regime Breakdown ===")
    print(pd.DataFrame(rows_t2).to_string(index=False))
    print("\n=== Leave-One-Unit-Out LGBM ===", louo)
    print("=== TreeSHAP Mean |SHAP| ===", shap_dict)


if __name__ == "__main__":
    main()
