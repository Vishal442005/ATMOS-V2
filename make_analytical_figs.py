import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.stats as stats

out_dirs = [
    r'c:\Users\Visha\Desktop\Project\manuscript_Atmos_V2\figures',
    r'c:\Users\Visha\Desktop\Project\elseiver atmos\figures',
    r'c:\Users\Visha\Desktop\Project\figures',
]
for d in out_dirs:
    os.makedirs(d, exist_ok=True)
out_dir = out_dirs[0]

def save_all(fig, fname):
    for d in out_dirs:
        fig.savefig(os.path.join(d, fname), dpi=300, bbox_inches='tight', pad_inches=0.05)

with open('tables/calibration_results.json') as f:
    cal_res = json.load(f)
oof_df = pd.read_csv('tables/oof_calibration_predictions.csv')
oof_df['dt_lst'] = pd.to_datetime(oof_df['dt_lst'])
t2_df = pd.read_csv('tables/table2_rh_regime_breakdown.csv')
t3_df = pd.read_csv('tables/table3_forecast_horizon_benchmark.csv')

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']
plt.rcParams['mathtext.fontset'] = 'dejavusans'
plt.rcParams['axes.linewidth'] = 1.2
plt.rcParams['grid.alpha'] = 0.35
plt.rcParams['grid.linestyle'] = '--'

# ==============================================================================
# FIGURE 2: Duty-Cycle Current Profile & 72h Overcast Endurance (\columnwidth)
# figsize=(5.6, 5.9) -> Scale in 3.45in col = 0.616x (11pt -> 6.8pt print)
# ==============================================================================
print("Generating polished Fig 2...")
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(5.6, 5.9), dpi=300)

t_cyc = np.linspace(0, 60, 1200)
i_cyc = np.zeros_like(t_cyc)
i_cyc[(t_cyc >= 0) & (t_cyc < 15)] = 265.0
i_cyc[(t_cyc >= 15) & (t_cyc < 20)] = 280.0
i_cyc[(t_cyc >= 20) & (t_cyc < 23)] = 125.0
i_cyc[(t_cyc >= 23)] = 0.015

ax1.axvspan(0, 15, color="#fef3c7", alpha=0.45)
ax1.axvspan(15, 20, color="#dbeafe", alpha=0.45)
ax1.axvspan(20, 23, color="#ede9fe", alpha=0.45)
ax1.axvspan(23, 60, color="#dcfce7", alpha=0.35)

ax1.step(t_cyc, i_cyc, where='post', color="#1e40af", lw=2.2, label=r"Terminal Current $I_{\mathrm{bat}}(t)$")
ax1.axhline(95.8, color="#dc2626", linestyle=":", lw=1.8, label=r"Cycle Avg ($I_{\mathrm{avg}} = 95.8\,$mA)")
ax1.legend(loc="upper right", framealpha=0.96, fontsize=8.8)

ax1.annotate("1. Pre-Heat\n(0–15s, 265 mA)", xy=(7.5, 265), xytext=(7.8, 315),
             ha="center", va="bottom", fontsize=8.6, fontweight="bold", color="#92400e",
             arrowprops=dict(arrowstyle="->", color="#92400e", lw=1.3),
             bbox=dict(boxstyle="round,pad=0.25", ec="#92400e", fc="white", lw=1.0))

ax1.annotate("2. Optics Read\n(15–20s, 280 mA)", xy=(17.5, 280), xytext=(29.0, 235),
             ha="left", va="center", fontsize=8.6, fontweight="bold", color="#1e40af",
             arrowprops=dict(arrowstyle="->", color="#1e40af", lw=1.3),
             bbox=dict(boxstyle="round,pad=0.25", ec="#1e40af", fc="white", lw=1.0))

ax1.annotate("3. Wi-Fi TX\n(20–23s, 125 mA)", xy=(21.5, 125), xytext=(30.0, 152),
             ha="left", va="center", fontsize=8.6, fontweight="bold", color="#5b21b6",
             arrowprops=dict(arrowstyle="->", color="#5b21b6", lw=1.3),
             bbox=dict(boxstyle="round,pad=0.25", ec="#5b21b6", fc="white", lw=1.0))

ax1.annotate("4. Deep Sleep\n" + r"(23–60s, 15 $\mu$A)", xy=(43.0, 2), xytext=(44.5, 52),
             ha="center", va="center", fontsize=8.6, fontweight="bold", color="#166534",
             arrowprops=dict(arrowstyle="->", color="#166534", lw=1.3),
             bbox=dict(boxstyle="round,pad=0.25", ec="#166534", fc="white", lw=1.0))

ax1.set_xlim(0, 60)
ax1.set_ylim(-15, 390)
ax1.set_xlabel(r"Nominal Cycle Time $t$ (seconds)", fontweight="bold", fontsize=10.5)
ax1.set_ylabel(r"Battery Current $I_{\mathrm{bat}}$ (mA)", fontweight="bold", fontsize=10.5)
ax1.set_title(r"(a) Duty-Cycle Current Profile ($T_{\mathrm{period}} = 60\,$s)", fontweight="bold", fontsize=11.2, pad=6)
ax1.tick_params(labelsize=9.5)
ax1.grid(True, linestyle="--", alpha=0.4)

# Subplot (b): Place both callouts completely clear of green SoC curve!
t_days = np.linspace(0, 96, 500)
p_solar = np.maximum(0, 180.0 * np.sin(np.pi * np.clip(t_days - 6, 0, 12) / 12.0) * (t_days <= 24) * (t_days >= 6))
soc = np.where(t_days <= 24, 85.0 + 15.0 * (t_days / 24.0), 100.0 - 77.8 * ((t_days - 24.0) / 72.0))

ax2.axvspan(0, 24, color="#fef3c7", alpha=0.35)
ax2.axvspan(24, 96, color="#e2e8f0", alpha=0.45)

ax2_solar = ax2.twinx()
l_sol = ax2_solar.plot(t_days, p_solar, color="#f59e0b", lw=2.0, linestyle="-.", label=r"Solar Power $P_{\mathrm{in}}$ (mW)")
ax2_solar.set_ylabel("Solar Power (mW)", color="#b45309", fontweight="bold", fontsize=10.5)
ax2_solar.set_ylim(-10, 235)
ax2_solar.tick_params(axis='y', labelcolor="#b45309", labelsize=9.5)

l_soc = ax2.plot(t_days, soc, color="#15803d", lw=2.5, label="Battery SoC (%)")
l_cut = ax2.axhline(20, color="#dc2626", linestyle=":", lw=1.8, label="Critical Cutoff (20%)")
ax2.axvline(24, color="black", linestyle="--", lw=1.5)

lines = l_soc + l_sol + [l_cut]
labels = [l.get_label() for l in lines]
ax2.legend(lines, labels, loc="upper right", framealpha=0.96, fontsize=8.4)

# Open zone below green line (t=27..56, y=38..55): soc(35)=88, soc(55)=66!
ax2.annotate("Overcast Onset\n" + r"Eco Mode ($T = 180\,$s)",
             xy=(24, 100), xytext=(28, 48),
             ha="left", va="center", fontsize=8.5, fontweight="bold", color="#1f2937",
             arrowprops=dict(arrowstyle="->", color="black", lw=1.3),
             bbox=dict(boxstyle="round,pad=0.28", ec="black", fc="white", lw=1.0))

# Open zone above green line & below legend (t=62..94, y=68..80): soc(75)=45, legend>=92!
ax2.annotate("End: 22.2% SoC\n(77.8 h > 72 h)",
             xy=(96, 22.2), xytext=(74, 72),
             ha="center", va="center", fontsize=8.5, fontweight="bold", color="#166534",
             arrowprops=dict(arrowstyle="->", color="#15803d", lw=1.3),
             bbox=dict(boxstyle="round,pad=0.28", ec="#15803d", fc="white", lw=1.0))

ax2.set_xlim(0, 96)
ax2.set_ylim(0, 122)
ax2.set_xlabel("Continuous Deployment Time (hours)", fontweight="bold", fontsize=10.5)
ax2.set_ylabel("Battery SoC (%)", fontweight="bold", fontsize=10.5)
ax2.set_title("(b) 72-Hour Zero-Solar Overcast Endurance", fontweight="bold", fontsize=11.2, pad=6)
ax2.tick_params(labelsize=9.5)
ax2.grid(True, linestyle="--", alpha=0.4)

plt.tight_layout(h_pad=1.6)
save_all(fig, 'fig2_power_state_duty_cycle.png')
plt.close(fig)
print("Saved polished fig2_power_state_duty_cycle.png")

# ==============================================================================
# FIGURE 3: Singularity-Free Hanel Mass Growth & Hysteresis (\columnwidth)
# ==============================================================================
print("Generating polished Fig 3...")
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(5.6, 5.9), dpi=300)

rh_range = np.linspace(20, 99.5, 500)
rh_capped = np.minimum(rh_range, 98.0)

ax1.axvspan(70, 100, color="#fee2e2", alpha=0.35)
for gamma, col, lab in zip([0.20, 0.28, 0.35], ["#059669", "#2563eb", "#dc2626"],
                           [r"Organic Aerosol ($\gamma=0.20$)", r"Urban Continental ($\gamma=0.28$)", r"Inorganic Salts ($\gamma=0.35$)"]):
    f_mass = (1.0 - rh_capped / 100.0) ** (-3.0 * gamma)
    ax1.plot(rh_range, f_mass, color=col, lw=2.4, label=lab)

ax1.axvline(70, color="#475569", linestyle="--", lw=1.5)
ax1.axvline(98, color="black", linestyle=":", lw=1.6)

# Place Deliquescence callout cleanly ABOVE red curve (red at RH=44 is 1.84; legend is above 3.9)
ax1.annotate("Deliquescence\nThreshold (RH = 70%)", xy=(70, 3.1), xytext=(42, 3.05),
             ha="center", va="center", fontsize=8.6, fontweight="bold", color="#334155",
             arrowprops=dict(arrowstyle="->", color="#475569", lw=1.3),
             bbox=dict(boxstyle="round,pad=0.26", ec="#475569", fc="white", lw=1.0))

ax1.annotate("Numerical Cap\n(RH = 98%)", xy=(98, 2.2), xytext=(86, 1.45),
             ha="center", va="center", fontsize=8.6, fontweight="bold", color="black",
             arrowprops=dict(arrowstyle="->", color="black", lw=1.3),
             bbox=dict(boxstyle="round,pad=0.26", ec="black", fc="white", lw=1.0))

ax1.set_xlim(20, 101)
ax1.set_ylim(0.85, 5.45)
ax1.set_xlabel("Relative Humidity RH (%)", fontweight="bold", fontsize=10.5)
ax1.set_ylabel(r"Mass Growth Factor $f_{\mathrm{mass}}(\mathrm{RH})$", fontweight="bold", fontsize=10.5)
ax1.set_title("(a) Singularity-Free Hänel Mass Growth", fontweight="bold", fontsize=11.2, pad=6)
ax1.tick_params(labelsize=9.5)
ax1.grid(True, linestyle="--", alpha=0.4)
ax1.legend(loc="upper left", framealpha=0.96, fontsize=8.8)

# Panel (b): Empirical RH-Regime RMSE Reduction from US EPA Burdens Creek (Table II)
x_bins = np.arange(len(t2_df))
w_b = 0.26
ax2.bar(x_bins - w_b, t2_df['Raw_RMSE'], width=w_b, color="#dc2626", edgecolor="black", lw=1.0, label="Raw Uncalibrated")
ax2.bar(x_bins,       t2_df['MLR_RMSE'], width=w_b, color="#f59e0b", edgecolor="black", lw=1.0, label="MLR Baseline")
ax2.bar(x_bins + w_b, t2_df['LGBM_RMSE'], width=w_b, color="#10b981", edgecolor="black", lw=1.0, label="ATMOS-V2 Mono-GBDT")

for i, row in t2_df.iterrows():
    ax2.text(i - w_b, row['Raw_RMSE'] + 0.08, f"{row['Raw_RMSE']:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#991b1b")
    ax2.text(i + w_b, row['LGBM_RMSE'] + 0.08, f"{row['LGBM_RMSE']:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#065f46")

ax2.set_xticks(x_bins)
ax2.set_xticklabels([f"{r['RH_Bin']}\n(N={int(r['N'])})" for _, r in t2_df.iterrows()], fontsize=8.8, fontweight="bold")
ax2.set_ylim(0, 4.95)
ax2.set_xlabel("Ambient Relative Humidity Regime", fontweight="bold", fontsize=10.5)
ax2.set_ylabel(r"Stratified RMSE ($\mu\mathrm{g/m}^3$)", fontweight="bold", fontsize=10.5)
ax2.set_title("(b) Empirical RH-Stratified Error Reduction (T640 FEM)", fontweight="bold", fontsize=11.0, pad=6)
ax2.tick_params(labelsize=9.2)
ax2.grid(True, axis="y", linestyle="--", alpha=0.4)
ax2.legend(loc="upper left", framealpha=0.96, fontsize=8.4)

plt.tight_layout(h_pad=1.6)
save_all(fig, 'fig3_hygroscopic_growth_deliquescence.png')
plt.close(fig)
print("Saved polished fig3_hygroscopic_growth_deliquescence.png")

# ==============================================================================
# FIGURE 4: 4-Panel Density Calibration Scatter (Real N=2,122 Temporal Block CV)
# ==============================================================================
print("Generating polished Fig 4 (Real N=2,122 Temporal Block CV)...")
fig, axs = plt.subplots(2, 2, figsize=(10.2, 8.4), dpi=300)

bam_true = oof_df['ref_pm25'].values
raw_pms = oof_df['raw_pm25'].values
mlr_pred = oof_df['pred_MLR'].values
rf_pred = oof_df['pred_RF'].values
atmos_pred = oof_df['pred_LightGBM_Mono'].values

cv_m = cal_res['temporal_block_cv']
def mstr(k):
    m = cv_m[k]
    return f"$R^2 = {m['R2']:.3f}$\n$\\mathrm{{RMSE}} = {m['RMSE']:.2f}\\,\\mu\\mathrm{{g/m}}^3$\n$\\mathrm{{MAE}} = {m['MAE']:.2f}\\,\\mu\\mathrm{{g/m}}^3$"

configs = [
    (axs[0, 0], "(a) Raw Low-Cost Optical Sensor", raw_pms, mstr("Raw"), "Reds"),
    (axs[0, 1], "(b) Multilinear Regression (MLR)", mlr_pred, mstr("MLR"), "YlOrBr"),
    (axs[1, 0], "(c) Standard Random Forest", rf_pred, mstr("RF"), "Blues"),
    (axs[1, 1], "(d) ATMOS-V2 Monotonic LightGBM", atmos_pred, mstr("LightGBM_Mono"), "viridis")
]

for ax, title, y_data, metric_str, cmap_name in configs:
    xy = np.vstack([bam_true, y_data])
    z = stats.gaussian_kde(xy)(xy)
    idx = z.argsort()
    x_s, y_s, z_s = bam_true[idx], y_data[idx], z[idx]

    ax.fill_between([0, 18], [0, 15.3], [0, 20.7], color="#f1f5f9", alpha=0.65, label=r"$\pm 15\%$ Band")
    ax.scatter(x_s, y_s, c=z_s, cmap=cmap_name, s=16, alpha=0.80, edgecolors="none")
    ax.plot([0, 18], [0, 18], color="black", linestyle="--", lw=1.7, label="1:1 Reference")
    slope, intercept, _, _, _ = stats.linregress(bam_true, y_data)
    ax.plot([0, 18], [intercept, intercept + slope * 18], color="#0f172a", lw=2.0, label=f"Fit ($m={slope:.2f}$)")

    ax.text(0.8, 12.8, metric_str, fontsize=9.6, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.35", ec="black", fc="white", lw=1.1, alpha=0.96))
    ax.set_xlim(0, 18)
    ax.set_ylim(0, 18)
    ax.set_xlabel(r"FEM Teledyne T640 Reference ($\mu\mathrm{g/m}^3$)", fontweight="bold", fontsize=10.6)
    ax.set_ylabel(r"Measured / Predicted ($\mu\mathrm{g/m}^3$)", fontweight="bold", fontsize=10.6)
    ax.set_title(title, fontweight="bold", fontsize=11.8, pad=8)
    ax.tick_params(labelsize=9.6)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="lower right", framealpha=0.96, fontsize=9.0)

plt.tight_layout(h_pad=1.5, w_pad=1.6)
save_all(fig, 'fig4_calib_scatter_density.png')
plt.close(fig)
print("Saved polished fig4_calib_scatter_density.png")

# ==============================================================================
# FIGURE 5: Bland-Altman Residual Agreement & Q-Q Normality (Real N=2,122!)
# ==============================================================================
print("Generating polished Fig 5 (Real N=2,122)...")
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(5.8, 6.2), dpi=300)

res_exact = atmos_pred - bam_true
bam_ba = 0.5 * (atmos_pred + bam_true)
rh_samples = oof_df['rh_pct'].values

mean_diff = np.mean(res_exact)
sd_diff = np.std(res_exact, ddof=1)
loa_upper = mean_diff + 1.96 * sd_diff
loa_lower = mean_diff - 1.96 * sd_diff
within_pct = 100.0 * np.mean((res_exact >= loa_lower) & (res_exact <= loa_upper))

sc = ax1.scatter(bam_ba, res_exact, c=rh_samples, cmap="viridis", alpha=0.68, s=16, edgecolors="none")
cbar = plt.colorbar(sc, ax=ax1, pad=0.02, aspect=16)
cbar.set_label("Ambient RH (%)", fontweight="bold", fontsize=9.8)
cbar.ax.tick_params(labelsize=9.0)

ax1.axhline(mean_diff, color="#dc2626", lw=2.1, label=f"Bias ({mean_diff:+.2f})")
ax1.axhline(loa_upper, color="black", linestyle="--", lw=1.7, label=f"+1.96 SD ({loa_upper:+.2f})")
ax1.axhline(loa_lower, color="black", linestyle="--", lw=1.7, label=f"-1.96 SD ({loa_lower:+.2f})")

ax1.set_xlim(2, 16.5)
ax1.set_ylim(-5.5, 6.5)
ax1.set_xlabel(r"Mean PM$_{2.5}$ Concentration ($\mu\mathrm{g/m}^3$)", fontweight="bold", fontsize=10.5)
ax1.set_ylabel(r"Error Residual ($\mu\mathrm{g/m}^3$)", fontweight="bold", fontsize=10.5)
ax1.set_title(f"(a) Bland-Altman Agreement ({within_pct:.1f}% Within Limits)", fontweight="bold", fontsize=11.0, pad=6)
ax1.tick_params(labelsize=9.5)
ax1.grid(True, linestyle="--", alpha=0.4)
ax1.legend(loc="upper center", ncol=3, framealpha=0.96, fontsize=8.2, columnspacing=0.7, handlelength=1.5)

osm, osr = stats.probplot(res_exact, dist="norm")
r_qq = np.corrcoef(osm[0], osm[1])[0, 1] ** 2
skew_qq = float(stats.skew(res_exact))
ax2.scatter(osm[0], osm[1], color="#2563eb", alpha=0.68, s=16, label=rf"Empirical Residuals ($N = {len(res_exact):,}$)")
ax2.plot(osm[0], osm[0] * sd_diff + mean_diff, color="#dc2626", lw=2.2, label="Theoretical Gaussian Fit")
ax2.text(1.45, -3.8, f"$R^2_{{\\mathrm{{Q-Q}}}} = {r_qq:.3f}$\nSkew $= {skew_qq:+.2f}$", fontsize=9.0, fontweight="bold",
         bbox=dict(boxstyle="round,pad=0.35", ec="black", fc="white", lw=1.1))

ax2.set_xlabel("Theoretical Standard Normal Quantiles", fontweight="bold", fontsize=10.5)
ax2.set_ylabel(r"Ordered Residuals ($\mu\mathrm{g/m}^3$)", fontweight="bold", fontsize=10.5)
ax2.set_title("(b) Normal Q-Q Probability Plot", fontweight="bold", fontsize=11.0, pad=6)
ax2.tick_params(labelsize=9.5)
ax2.grid(True, linestyle="--", alpha=0.4)
ax2.legend(loc="upper left", framealpha=0.96, fontsize=9.0)

plt.tight_layout(h_pad=1.6)
save_all(fig, 'fig5_bland_altman_residuals.png')
plt.close(fig)
print("Saved polished fig5_bland_altman_residuals.png")

# ==============================================================================
# FIGURE 7: Multi-Horizon Error Decay (Real Table III Numbers!)
# ==============================================================================
print("Generating polished Fig 7 (Real Table III)...")
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(5.6, 5.9), dpi=300)

horizons = np.array([1, 6, 12, 24])
def get_h_series(model_name, col):
    return np.array([t3_df[(t3_df['Horizon'] == f"t+{h}h") & (t3_df['Model'] == model_name)][col].values[0] for h in horizons])

rmse_p = get_h_series("Persistence", "RMSE")
rmse_a = get_h_series("Ridge_AR24", "RMSE")
rmse_r = get_h_series("RF", "RMSE")
rmse_v = get_h_series("BiLSTM_LSTM", "RMSE")

mae_p  = get_h_series("Persistence", "MAE")
mae_a  = get_h_series("Ridge_AR24", "MAE")
mae_r  = get_h_series("RF", "MAE")
mae_v  = get_h_series("BiLSTM_LSTM", "MAE")

ax1.plot(horizons, rmse_p, 's--', color="#dc2626", lw=2.1, markersize=6.5, label="Naïve Persistence")
ax1.plot(horizons, rmse_a, '^--', color="#f59e0b", lw=2.1, markersize=6.5, label="Ridge-AR(24)")
ax1.plot(horizons, rmse_r, 'o--', color="#3b82f6", lw=2.1, markersize=6.5, label="Random Forest")
ax1.plot(horizons, rmse_v, 'D-',  color="#10b981", lw=2.6, markersize=7.0, label="ATMOS-V2 BiLSTM-LSTM")

ax1.set_xticks([1, 6, 12, 18, 24])
ax1.set_xticklabels(["t+1h", "t+6h", "t+12h", "t+18h", "t+24h"], fontweight="semibold")
ax1.set_xlim(0.5, 25.0)
ax1.set_ylim(0.4, 3.45)
ax1.set_xlabel("Forecast Lead Horizon", fontweight="bold", fontsize=10.5)
ax1.set_ylabel(r"Forecast RMSE ($\mu\mathrm{g/m}^3$)", fontweight="bold", fontsize=10.5)
ax1.set_title("(a) Multi-Step RMSE (Contiguous Holdout)", fontweight="bold", fontsize=11.2, pad=6)
ax1.tick_params(labelsize=9.5)
ax1.grid(True, linestyle="--", alpha=0.4)
ax1.legend(loc="upper left", framealpha=0.96, fontsize=8.6)

ax2.plot(horizons, mae_p, 's--', color="#dc2626", lw=2.1, markersize=6.5, label="Naïve Persistence")
ax2.plot(horizons, mae_a, '^--', color="#f59e0b", lw=2.1, markersize=6.5, label="Ridge-AR(24)")
ax2.plot(horizons, mae_r, 'o--', color="#3b82f6", lw=2.1, markersize=6.5, label="Random Forest")
ax2.plot(horizons, mae_v, 'D-',  color="#10b981", lw=2.6, markersize=7.0, label="ATMOS-V2 BiLSTM-LSTM")

ax2.set_xticks([1, 6, 12, 18, 24])
ax2.set_xticklabels(["t+1h", "t+6h", "t+12h", "t+18h", "t+24h"], fontweight="semibold")
ax2.set_xlim(0.5, 25.0)
ax2.set_ylim(0.3, 3.15)
ax2.set_xlabel("Forecast Lead Horizon", fontweight="bold", fontsize=10.5)
ax2.set_ylabel(r"Forecast MAE ($\mu\mathrm{g/m}^3$)", fontweight="bold", fontsize=10.5)
ax2.set_title("(b) Multi-Step MAE (Contiguous Holdout)", fontweight="bold", fontsize=11.2, pad=6)
ax2.tick_params(labelsize=9.5)
ax2.grid(True, linestyle="--", alpha=0.4)
ax2.legend(loc="upper left", framealpha=0.96, fontsize=8.6)

plt.tight_layout(h_pad=1.6)
save_all(fig, 'fig7_multi_horizon_rmse_decay.png')
plt.close(fig)
print("Saved polished fig7_multi_horizon_rmse_decay.png")

# ==============================================================================
# FIGURE 8: Real TreeSHAP Feature Importance & 31-Day Multi-Node Drift Tracking
# ==============================================================================
print("Generating polished Fig 8 (Real TreeSHAP & 31-day drift)...")
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(5.6, 5.9), dpi=300)

shap_raw = cal_res['treeshap_mean_abs']
label_map = {
    "raw_pm25": r"Raw PM$_{2.5}$ Signal",
    "hour_cos": r"Diurnal $\cos(2\pi h/24)$",
    "temp_c": "Ambient Temperature",
    "hour_sin": r"Diurnal $\sin(2\pi h/24)$",
    "hanel_gf": "Hänel Growth Factor",
    "dewpoint_dep": "Dew-Point Depression",
    "rh_eff": r"Clamped RH$_{\mathrm{eff}}$",
}
items = sorted(shap_raw.items(), key=lambda kv: kv[1], reverse=True)
features = [label_map[k] for k, _ in items]
tot_shap = sum(v for _, v in items)
shap_vals = [v / tot_shap for _, v in items]
colors = ["#2563eb", "#06b6d4", "#f59e0b", "#8b5cf6", "#10b981", "#ec4899", "#64748b"]

y_pos = np.arange(len(features))
bars = ax1.barh(y_pos, shap_vals, color=colors, edgecolor="black", lw=1.2, height=0.62)
ax1.set_yticks(y_pos)
ax1.set_yticklabels(features, fontsize=9.2, fontweight="bold")
ax1.invert_yaxis()
for bar, (_, raw_v) in zip(bars, items):
    w = bar.get_width()
    ax1.text(w + 0.012, bar.get_y() + bar.get_height()/2.0, f"{w*100:.1f}% ({raw_v:.2f})",
             va="center", ha="left", fontsize=8.6, fontweight="bold", color="#0f172a")

ax1.set_xlim(0, 0.78)
ax1.set_xlabel(r"Normalized TreeSHAP Attribution ($|\phi_i| / \sum |\phi|$)", fontweight="bold", fontsize=10.2)
ax1.set_title("(a) Global TreeSHAP Feature Importance", fontweight="bold", fontsize=11.2, pad=6)
ax1.tick_params(labelsize=9.5)
ax1.grid(True, axis="x", linestyle="--", alpha=0.4)

oof_df['day'] = (oof_df['dt_lst'] - oof_df['dt_lst'].min()).dt.total_seconds() / 86400.0
oof_df['day_bin'] = oof_df['day'].astype(int)
daily = oof_df.groupby('day_bin').agg(
    raw_bias=('raw_pm25', lambda s: np.mean(s - oof_df.loc[s.index, 'ref_pm25'])),
    cal_bias=('pred_LightGBM_Mono', lambda s: np.mean(s - oof_df.loc[s.index, 'ref_pm25'])),
).reset_index()

ax2.plot(daily['day_bin'], daily['raw_bias'], 'o-', color="#dc2626", lw=1.9, markersize=4.5, label="Raw Uncalibrated Daily Bias")
ax2.plot(daily['day_bin'], daily['cal_bias'], 's-', color="#10b981", lw=2.1, markersize=4.5, label="ATMOS-V2 Calibrated Daily Bias")
ax2.axhline(0.0, color="black", linestyle="--", lw=1.4, label="FEM T640 Zero-Bias Reference")
ax2.fill_between(daily['day_bin'], -1.0, 1.0, color="#a7f3d0", alpha=0.35, label=r"$\pm 1.0\,\mu\mathrm{g/m}^3$ Stability Band")

ax2.set_xlim(0, 30)
ax2.set_ylim(-5.5, 2.5)
ax2.set_xlabel("Co-Location Campaign Day (Aug 2019)", fontweight="bold", fontsize=10.5)
ax2.set_ylabel(r"Daily Mean Bias ($\mu\mathrm{g/m}^3$)", fontweight="bold", fontsize=10.5)
ax2.set_title("(b) 31-Day Multi-Node Bias Stability vs. FEM T640", fontweight="bold", fontsize=11.2, pad=6)
ax2.tick_params(labelsize=9.5)
ax2.grid(True, linestyle="--", alpha=0.4)
ax2.legend(loc="lower right", framealpha=0.96, fontsize=8.2)

plt.tight_layout(h_pad=1.6)
save_all(fig, 'fig8_shap_feature_importance.png')
plt.close(fig)
print("Saved polished fig8_shap_feature_importance.png")
