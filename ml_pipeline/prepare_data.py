"""Prepare and align US EPA sensortoolkit Burdens Creek co-location dataset."""
import os
import urllib.request
import pandas as pd

RAW_DIR = os.path.join("data", "raw")
OUT_CSV = os.path.join("data", "burdens_creek_hourly_colocated.csv")
BASE_URL = "https://raw.githubusercontent.com/USEPA/sensortoolkit/master/example_datasets/"
FILES = [
    "airnowtech_example_reference_data.csv",
    "toco_toucan_RT01_raw.csv",
    "toco_toucan_RT02_raw.csv",
    "toco_toucan_RT03_raw.csv",
]


def download_raw() -> None:
    os.makedirs(RAW_DIR, exist_ok=True)
    for fn in FILES:
        dst = os.path.join(RAW_DIR, fn)
        if not os.path.exists(dst):
            req = urllib.request.Request(BASE_URL + fn, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r, open(dst, "wb") as f:
                f.write(r.read())


def build_hourly_dataset() -> pd.DataFrame:
    download_raw()
    ref = pd.read_csv(os.path.join(RAW_DIR, "airnowtech_example_reference_data.csv"))
    ref["dt_lst"] = pd.to_datetime(ref["Date (LST)"] + " " + ref["Time (LST)"])

    def _extract(param: str, col: str) -> pd.DataFrame:
        sub = ref[(ref["Param"] == param) & (ref["QC Code"] == 0)][["dt_lst", "Value"]]
        return sub.rename(columns={"Value": col})

    ref_hr = (
        _extract("PM2.5-88101", "ref_pm25")
        .merge(_extract("RHUM", "ref_rh"), on="dt_lst", how="outer")
        .merge(_extract("TEMP", "ref_temp_c"), on="dt_lst", how="outer")
        .sort_values("dt_lst")
    )

    frames = []
    for unit in ["RT01", "RT02", "RT03"]:
        raw = pd.read_csv(os.path.join(RAW_DIR, f"toco_toucan_{unit}_raw.csv"), skiprows=5)
        raw = raw[raw["Inlet"].astype(str).str.strip() == "Sample"].copy()
        raw["dt_lst"] = pd.to_datetime(raw["Time"])
        raw["hour_lst"] = raw["dt_lst"].dt.floor("h")
        hr = (
            raw.groupby("hour_lst")
            .agg(
                raw_pm25=("PM2.5 (µg/m³)", "mean"),
                temp_c=("TEMP (°C)", "mean"),
                rh_pct=("RH (%)", "mean"),
                no2_ppb=("NO2 (ppb)", "mean"),
                o3_ppb=("O3 (ppb)", "mean"),
                n_samples=("PM2.5 (µg/m³)", "count"),
            )
            .reset_index()
            .rename(columns={"hour_lst": "dt_lst"})
        )
        hr = hr[hr["n_samples"] >= 45]
        hr["unit_id"] = unit
        merged = hr.merge(ref_hr, on="dt_lst", how="inner").dropna(
            subset=["raw_pm25", "ref_pm25", "temp_c", "rh_pct"]
        )
        frames.append(merged)

    df = pd.concat(frames, ignore_index=True).sort_values(["unit_id", "dt_lst"]).reset_index(drop=True)
    df.to_csv(OUT_CSV, index=False)
    return df


if __name__ == "__main__":
    df = build_hourly_dataset()
    print(f"Prepared {len(df)} paired hourly records -> {OUT_CSV}")
