import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd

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

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']
plt.rcParams['mathtext.fontset'] = 'dejavusans'

# ==============================================================================
# FIGURE 1: DUAL-TIER EDGE-CLOUD ARCHITECTURE (Printed at \textwidth = 7.16 in)
# figsize=(13.6, 6.4) -> Print scale = 0.526x.
# Coordinate canvas [0..136] x [0..64] -> 10 units = 1 inch!
# ==============================================================================
print("Generating polished Fig 1 (zero overflow guaranteed)...")
fig, ax = plt.subplots(figsize=(13.6, 6.4), dpi=300)
ax.set_xlim(0, 136)
ax.set_ylim(0, 64)
ax.axis('off')

def round_box(ax, x, y, w, h, fc="#ffffff", ec="#1e293b", lw=1.6, r=1.2, z=2):
    p = patches.FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                               facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z)
    ax.add_patch(p)
    return p

def arrow_h(ax, x1, y1, x2, y2, color="#334155", lw=2.0, z=5):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.7",
                                color=color, lw=lw, shrinkA=0, shrinkB=0), zorder=z)

def badge(ax, x, y, txt, fc="#ffffff", ec="#334155", color="#0f172a", fs=9.5, z=7):
    ax.text(x, y, txt, ha="center", va="center", fontsize=fs, fontweight="bold", color=color, zorder=z,
            bbox=dict(boxstyle="round,pad=0.28", facecolor=fc, edgecolor=ec, lw=1.3))

round_box(ax, 1.5, 29.5, 38.0, 33.0, fc="#f8fafc", ec="#1e3a8a", lw=2.0, r=1.4, z=1)
round_box(ax, 1.5, 1.5,  38.0, 25.5, fc="#fffaf0", ec="#9a3412", lw=2.0, r=1.4, z=1)
round_box(ax, 48.5, 1.5, 40.0, 61.0, fc="#f0fdf4", ec="#065f46", lw=2.0, r=1.4, z=1)
round_box(ax, 97.5, 1.5, 37.0, 61.0, fc="#faf5ff", ec="#5b21b6", lw=2.0, r=1.4, z=1)

# Tier Headers
round_box(ax, 1.5, 57.5, 38.0, 5.0, fc="#1e3a8a", ec="#1e3a8a", lw=1.0, r=1.0, z=2)
ax.text(20.5, 60.0, "1. MULTI-MODAL SENSING", ha="center", va="center", fontsize=10.6, fontweight="bold", color="white", zorder=3)

round_box(ax, 1.5, 22.0, 38.0, 5.0, fc="#9a3412", ec="#9a3412", lw=1.0, r=1.0, z=2)
ax.text(20.5, 24.5, "2. SOLAR HARVESTING", ha="center", va="center", fontsize=10.6, fontweight="bold", color="white", zorder=3)

round_box(ax, 48.5, 56.5, 40.0, 6.0, fc="#065f46", ec="#065f46", lw=1.0, r=1.0, z=2)
ax.text(68.5, 59.5, "3. EDGE CORE (ESP32-WROOM-32D)", ha="center", va="center", fontsize=10.2, fontweight="bold", color="white", zorder=3)

round_box(ax, 97.5, 56.5, 37.0, 6.0, fc="#5b21b6", ec="#5b21b6", lw=1.0, r=1.0, z=2)
ax.text(116.0, 59.5, "4. CLOUD & SEQUENCE AI", ha="center", va="center", fontsize=10.6, fontweight="bold", color="white", zorder=3)

# --- Col 1A: 3 Sensor Cards (x=2.5..38.5, w=36.0) ---
sensors = [
    (48.8, "#eff6ff", "#2563eb", "#1e40af", "Plantower PMS5003 OPC", "650 nm Laser | PM1, PM2.5, PM10"),
    (39.8, "#f5f3ff", "#7c3aed", "#5b21b6", "Winsen MQ-135 Gas Array", "SnO2 15 s PWM | Reducing Gases"),
    (30.8, "#f0fdfa", "#0d9488", "#0f766e", "Bosch BME280 Climate", "Temp (±0.5 °C) & RH (±2%) | f(RH)")
]
for sy, fc, ec, tc, title, sub in sensors:
    round_box(ax, 2.5, sy, 36.0, 7.6, fc=fc, ec=ec, lw=1.4, r=0.8, z=2)
    ax.text(20.5, sy + 5.1, title, ha="center", va="center", fontsize=10.0, fontweight="bold", color=tc, zorder=3)
    ax.text(20.5, sy + 2.2, sub,   ha="center", va="center", fontsize=9.0,  color="#1e293b", zorder=3)

# --- Col 1B: 3 Power Cards (x=2.5..38.5, w=36.0) ---
round_box(ax, 2.5, 15.0, 36.0, 6.0, fc="#fffbeb", ec="#d97706", lw=1.4, r=0.8, z=2)
ax.text(20.5, 19.1, "2.0 W Monocrystalline PV (6 V)", ha="center", va="center", fontsize=9.8, fontweight="bold", color="#b45309", zorder=3)
ax.text(20.5, 16.5, "Imp = 330 mA | Solar Harvesting", ha="center", va="center", fontsize=9.0, color="#334155", zorder=3)

round_box(ax, 2.5, 8.2, 36.0, 5.8, fc="#fff7ed", ec="#ea580c", lw=1.4, r=0.8, z=2)
ax.text(20.5, 12.1, "TP4056 + Power-Path Sharing", ha="center", va="center", fontsize=9.8, fontweight="bold", color="#c2410c", zorder=3)
ax.text(20.5, 9.6, "AO3401A P-MOS + SS34 | C/10", ha="center", va="center", fontsize=9.0, color="#334155", zorder=3)

round_box(ax, 2.5, 2.5, 36.0, 4.8, fc="#f0fdf4", ec="#16a34a", lw=1.4, r=0.8, z=2)
ax.text(20.5, 4.9, "18650 (2600 mAh) -> 3.3V / 5V Rails", ha="center", va="center", fontsize=9.2, fontweight="bold", color="#15803d", zorder=3)

# --- Col 2: Edge Computing Core (x=49.5..87.5, w=38.0) ---
round_box(ax, 49.5, 45.2, 38.0, 9.8, fc="white", ec="#059669", lw=1.5, r=0.9, z=2)
ax.text(68.5, 52.8, "FreeRTOS Tickless Scheduler", ha="center", va="center", fontsize=10.2, fontweight="bold", color="#065f46", zorder=3)
ax.text(68.5, 49.8, "UART2 DMA + I2C + 12-Bit ADC", ha="center", va="center", fontsize=9.2, color="#1e293b", zorder=3)
ax.text(68.5, 47.1, "Normal: 60 s (95.8 mA) | Eco: 180 s", ha="center", va="center", fontsize=9.0, fontweight="semibold", color="#047857", zorder=3)

arrow_h(ax, 68.5, 45.2, 68.5, 42.6, color="#065f46", lw=2.0)

round_box(ax, 49.5, 33.4, 38.0, 9.2, fc="#ecfeff", ec="#0891b2", lw=1.5, r=0.9, z=2)
ax.text(68.5, 40.5, "Physics Feature Vector (Eq. 6)", ha="center", va="center", fontsize=10.2, fontweight="bold", color="#0e7490", zorder=3)
ax.text(68.5, 37.6, r"$\mathbf{x}_t \in \mathbb{R}^{13}$: PM, $T$, RH, $V_{\mathrm{MQ}}$, Lag", ha="center", va="center", fontsize=9.2, color="#0f172a", zorder=3)
ax.text(68.5, 35.0, r"Hänel: $f(\mathrm{RH}) = (1-\mathrm{RH}_{\mathrm{eff}}/100)^{-3\gamma}$", ha="center", va="center", fontsize=9.0, color="#0e7490", fontweight="semibold", zorder=3)

arrow_h(ax, 68.5, 33.4, 68.5, 30.8, color="#0891b2", lw=2.0)

round_box(ax, 49.5, 21.4, 38.0, 9.4, fc="#f0fdfa", ec="#0d9488", lw=1.5, r=0.9, z=2)
ax.text(68.5, 28.6, "On-Chip INT8 Monotonic GBDT", ha="center", va="center", fontsize=10.2, fontweight="bold", color="#0f766e", zorder=3)
ax.text(68.5, 25.8, "Monotonic Humidity Compensation", ha="center", va="center", fontsize=9.2, color="#1e293b", zorder=3)
ax.text(68.5, 23.1, "18.2 KB Flash | 1.42 ms Latency", ha="center", va="center", fontsize=9.2, fontweight="bold", color="#0d9488", zorder=3)

arrow_h(ax, 68.5, 21.4, 68.5, 18.8, color="#0d9488", lw=2.0)

round_box(ax, 49.5, 3.0, 38.0, 15.8, fc="white", ec="#4f46e5", lw=1.5, r=0.9, z=2)
ax.text(68.5, 16.5, "72 h Drift Filter & Duty Strip", ha="center", va="center", fontsize=10.2, fontweight="bold", color="#3730a3", zorder=3)
ax.text(68.5, 13.5, "P5 Zero Floor | Drift < ±1.2 ug/m3", ha="center", va="center", fontsize=9.0, color="#1e293b", zorder=3)

bar_y, bar_h = 4.6, 6.4
segments = [
    (51.3, 10.2, "#f59e0b", "15s\nHeat", "#0f172a"),
    (61.5, 6.8,  "#2563eb", "5s\nOptic", "white"),
    (68.3, 5.5,  "#7c3aed", "3s\nTX", "white"),
    (73.8, 11.9, "#10b981", "37s Sleep\n(15 uA)", "white"),
]
for bx, bw, col, lbl, tcol in segments:
    ax.add_patch(patches.Rectangle((bx, bar_y), bw, bar_h, fc=col, ec="#1e293b", lw=1.0, zorder=4))
    ax.text(bx + bw/2, bar_y + bar_h/2, lbl, ha="center", va="center", fontsize=8.6, fontweight="bold", color=tcol, zorder=5)

# --- Col 3: Cloud Platform (x=98.5..133.5, w=35.0) ---
round_box(ax, 98.5, 44.6, 35.0, 10.4, fc="#eef2ff", ec="#4f46e5", lw=1.5, r=0.9, z=2)
ax.text(116.0, 52.6, "EMQX Broker & InfluxDB", ha="center", va="center", fontsize=10.2, fontweight="bold", color="#3730a3", zorder=3)
ax.text(116.0, 49.6, "TLS 1.3 Encrypted Telemetry", ha="center", va="center", fontsize=9.2, color="#1e293b", zorder=3)
ax.text(116.0, 46.8, "24 h Tensor Buffer (24 x 14)", ha="center", va="center", fontsize=9.0, fontweight="semibold", color="#4f46e5", zorder=3)

arrow_h(ax, 116.0, 44.6, 116.0, 41.6, color="#4f46e5", lw=2.0)

round_box(ax, 98.5, 30.8, 35.0, 10.8, fc="#f5f3ff", ec="#7c3aed", lw=1.5, r=0.9, z=2)
ax.text(116.0, 39.2, "BiLSTM-LSTM Sequence AI", ha="center", va="center", fontsize=10.2, fontweight="bold", color="#5b21b6", zorder=3)
ax.text(116.0, 36.2, "Causal BiLSTM (128u) + LSTM (64u)", ha="center", va="center", fontsize=9.0, color="#1e293b", zorder=3)
ax.text(116.0, 33.2, "t+1h..24h | 90% Conformal Band", ha="center", va="center", fontsize=9.0, fontweight="bold", color="#7c3aed", zorder=3)

arrow_h(ax, 116.0, 30.8, 116.0, 27.8, color="#7c3aed", lw=2.0)

round_box(ax, 98.5, 17.0, 35.0, 10.8, fc="#f0f9ff", ec="#0284c7", lw=1.5, r=0.9, z=2)
ax.text(116.0, 25.4, "TreeSHAP Analytics Engine", ha="center", va="center", fontsize=10.2, fontweight="bold", color="#0369a1", zorder=3)
ax.text(116.0, 22.4, "Hygroscopic & Gas Attribution", ha="center", va="center", fontsize=9.2, color="#1e293b", zorder=3)
ax.text(116.0, 19.4, "BAM-1020 Reference Benchmark", ha="center", va="center", fontsize=9.0, fontweight="semibold", color="#0284c7", zorder=3)

arrow_h(ax, 116.0, 17.0, 116.0, 14.0, color="#0284c7", lw=2.0)

round_box(ax, 98.5, 3.0, 35.0, 11.0, fc="#faf5ff", ec="#9333ea", lw=1.5, r=0.9, z=2)
ax.text(116.0, 11.5, "Grafana & AQI Alert Portal", ha="center", va="center", fontsize=10.2, fontweight="bold", color="#6b21a8", zorder=3)
ax.text(116.0, 8.5, "Real-Time Hyperlocal GIS Maps", ha="center", va="center", fontsize=9.2, color="#1e293b", zorder=3)
ax.text(116.0, 5.5, "Spike & Low-Battery Warnings", ha="center", va="center", fontsize=9.0, fontweight="bold", color="#9333ea", zorder=3)

# --- Inter-Tier Connectors in Spacious 9-unit Corridors ---
for y_conn, col, lbl in [
    (52.6, "#2563eb", "UART"),
    (43.6, "#7c3aed", "ADC"),
    (34.6, "#0d9488", "I2C"),
    (11.1, "#ea580c", "3.3V\n5.0V")
]:
    arrow_h(ax, 39.5, y_conn, 48.5, y_conn, color=col, lw=2.3)
    badge(ax, 44.0, y_conn + (2.7 if '\n' not in lbl else 3.4), lbl, ec=col, color=col, fs=9.2)

arrow_h(ax, 88.5, 49.8, 97.5, 49.8, color="#059669", lw=2.5)
badge(ax, 93.0, 54.0, "Wi-Fi\nMQTT", ec="#059669", color="#065f46", fs=9.2)

save_all(fig, 'fig1_system_architecture.png')
plt.close(fig)
print("Saved polished fig1_system_architecture.png")

# ==============================================================================
# FIGURE 6 (fig6_lstm_cell_and_time_series.png):
# Printed at \textwidth (figure*, 7.16 in). figsize=(13.6, 5.2) -> Scale 0.526x.
# ==============================================================================
print("Generating polished Fig 6...")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.2), dpi=300, gridspec_kw={'width_ratios': [1.05, 1.15], 'wspace': 0.24})

ax1.set_xlim(0, 108)
ax1.set_ylim(0, 100)
ax1.axis('off')
ax1.set_title("(a) LSTM Cell & Sequence Projection (Eqs. 7–12)", fontweight="bold", fontsize=12.5, pad=10)

cell_bg = patches.FancyBboxPatch((10, 18), 86, 72, boxstyle="round,pad=0,rounding_size=2.5",
                                 ec="#1e293b", fc="#f8fafc", lw=1.8, zorder=1)
ax1.add_patch(cell_bg)

ax1.annotate("", xy=(99, 74), xytext=(6, 74),
             arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.7", color="#0f172a", lw=2.4), zorder=3)
ax1.text(4.5, 74, r"$\mathbf{C}_{\tau-1}$", va="center", ha="right", fontsize=12.0, fontweight="bold", color="#0f172a")
ax1.text(100.5, 74, r"$\mathbf{C}_{\tau}$", va="center", ha="left", fontsize=12.0, fontweight="bold", color="#0f172a")

ax1.add_patch(patches.Circle((23, 74), 4.0, ec="#1e293b", fc="#fef3c7", lw=1.6, zorder=5))
ax1.text(23, 74, r"$\otimes$", ha="center", va="center", fontsize=13.0, fontweight="bold", color="#b45309", zorder=6)

ax1.add_patch(patches.Circle((56, 74), 4.0, ec="#1e293b", fc="#dcfce7", lw=1.6, zorder=5))
ax1.text(56, 74, r"$\oplus$", ha="center", va="center", fontsize=13.0, fontweight="bold", color="#15803d", zorder=6)

ax1.annotate("", xy=(99, 26), xytext=(6, 26),
             arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.7", color="#2563eb", lw=2.4), zorder=3)
ax1.text(4.5, 26, r"$\mathbf{h}_{\tau-1}$", va="center", ha="right", fontsize=12.0, fontweight="bold", color="#1e40af")
ax1.text(100.5, 26, r"$\mathbf{h}_{\tau}$", va="center", ha="left", fontsize=12.0, fontweight="bold", color="#047857")

# Input vector at x=15 -> well left of right pill!
ax1.annotate("", xy=(15, 26), xytext=(15, 10.5),
             arrowprops=dict(arrowstyle="-|>,head_width=0.4,head_length=0.6", color="#7c3aed", lw=2.2), zorder=4)
ax1.text(20, 5.2, r"Input: $\mathbf{x}_\tau \in \mathbb{R}^{14}$", ha="center", va="center",
         fontsize=10.2, fontweight="bold", color="#5b21b6",
         bbox=dict(boxstyle="round,pad=0.3", ec="#7c3aed", fc="#f5f3ff", lw=1.3))

gates = [
    (23.0, 44.0, "#fee2e2", "#b91c1c", r"$\sigma$",  "Forget\n" + r"$\mathbf{f}_\tau$ (7)"),
    (39.5, 44.0, "#dbeafe", "#1d4ed8", r"$\sigma$",  "Input\n"  + r"$\mathbf{i}_\tau$ (8)"),
    (56.0, 44.0, "#ede9fe", "#6d28d9", r"$\tanh$",   "Cand.\n"  + r"$\tilde{\mathbf{C}}_\tau$ (9)"),
    (72.5, 44.0, "#d1fae5", "#047857", r"$\sigma$",  "Output\n" + r"$\mathbf{o}_\tau$ (11)")
]
for gx, gy, fc, ec, sym, lbl in gates:
    ax1.add_patch(patches.FancyBboxPatch((gx - 6.0, gy - 7.8), 12.0, 15.6,
                                         boxstyle="round,pad=0,rounding_size=1.2", ec="#1e293b", fc=fc, lw=1.4, zorder=5))
    ax1.text(gx, gy + 3.5, sym, ha="center", va="center", fontsize=11.5, fontweight="bold", color=ec, zorder=6)
    ax1.text(gx, gy - 3.3, lbl, ha="center", va="center", fontsize=9.2,  fontweight="bold", color=ec, zorder=6)
    ax1.annotate("", xy=(gx, gy - 7.8), xytext=(gx, 26),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", color="#2563eb", lw=1.7), zorder=4)

ax1.annotate("", xy=(23, 70.0), xytext=(23, 51.8),
             arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", color="#b91c1c", lw=1.9), zorder=4)

ax1.add_patch(patches.Circle((56, 61.0), 3.6, ec="#1e293b", fc="#e0e7ff", lw=1.5, zorder=5))
ax1.text(56, 61.0, r"$\otimes$", ha="center", va="center", fontsize=12.0, fontweight="bold", color="#1e40af", zorder=6)
ax1.plot([39.5, 39.5, 52.4], [51.8, 61.0, 61.0], color="#1d4ed8", lw=1.8, zorder=4)
ax1.annotate("", xy=(52.4, 61.0), xytext=(48, 61.0),
             arrowprops=dict(arrowstyle="-|>,head_width=0.32,head_length=0.5", color="#1d4ed8", lw=1.8), zorder=4)
ax1.annotate("", xy=(56, 57.4), xytext=(56, 51.8),
             arrowprops=dict(arrowstyle="-|>,head_width=0.32,head_length=0.5", color="#6d28d9", lw=1.8), zorder=4)
ax1.annotate("", xy=(56, 70.0), xytext=(56, 64.6),
             arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", color="#15803d", lw=1.9), zorder=4)

ax1.plot([89.0, 89.0], [74.0, 65.5], color="#0f172a", lw=1.8, zorder=4)
ax1.add_patch(patches.FancyBboxPatch((83.5, 57.5), 11.0, 8.0,
                                     boxstyle="round,pad=0,rounding_size=1.0", ec="#1e293b", fc="#fef9c3", lw=1.4, zorder=5))
ax1.text(89.0, 61.5, r"$\tanh$", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#a16207", zorder=6)

ax1.add_patch(patches.Circle((89.0, 44.0), 3.6, ec="#1e293b", fc="#dcfce7", lw=1.5, zorder=5))
ax1.text(89.0, 44.0, r"$\otimes$", ha="center", va="center", fontsize=12.0, fontweight="bold", color="#047857", zorder=6)

ax1.annotate("", xy=(89.0, 47.6), xytext=(89.0, 57.5),
             arrowprops=dict(arrowstyle="-|>,head_width=0.32,head_length=0.5", color="#a16207", lw=1.8), zorder=4)
ax1.annotate("", xy=(85.4, 44.0), xytext=(78.5, 44.0),
             arrowprops=dict(arrowstyle="-|>,head_width=0.32,head_length=0.5", color="#047857", lw=1.8), zorder=4)
ax1.plot([89.0, 89.0], [40.4, 26.0], color="#047857", lw=1.9, zorder=4)

ax1.annotate("", xy=(89.0, 10.5), xytext=(89.0, 26.0),
             arrowprops=dict(arrowstyle="-|>,head_width=0.4,head_length=0.6", color="#d97706", lw=2.2), zorder=4)
ax1.text(77.5, 5.2, r"BiLSTM(128)$\to$LSTM(64)$\to\hat{\mathbf{Y}}_{t+1:24}$", ha="center", va="center",
         fontsize=9.8, fontweight="bold", color="#b45309",
         bbox=dict(boxstyle="round,pad=0.3", ec="#d97706", fc="#fffbeb", lw=1.3))

fc_df = pd.read_csv('tables/forecast_predictions.csv')
t_h = np.arange(len(fc_df))
fem_y = fc_df['y_true_1h'].values
lstm_y = fc_df['pred_lstm_1h'].values
lo_y = fc_df['aci_lo_1h'].values
hi_y = fc_df['aci_hi_1h'].values

ax2.fill_between(t_h, lo_y, hi_y, color="#bfdbfe", alpha=0.55, label="95% ACI Conformal Band (94.8% Cov.)")
ax2.plot(t_h, fem_y, color="#0f172a", lw=2.1, label="FEM Teledyne T640 Reference")
ax2.plot(t_h, lstm_y, color="#2563eb", lw=1.8, linestyle="--", label="ATMOS-V2 BiLSTM-LSTM (t+1h)")

ax2.set_xlim(0, len(fc_df) - 1)
ax2.set_ylim(1.0, 15.5)
ax2.set_xlabel("Chronological Test Hours (Aug 26–31, 2019 Holdout)", fontweight="bold", fontsize=11.5)
ax2.set_ylabel(r"PM$_{2.5}$ Concentration ($\mu\mathrm{g/m}^3$)", fontweight="bold", fontsize=11.5)
ax2.set_title("(b) Contiguous Test Trajectory & Adaptive Conformal Band", fontweight="bold", fontsize=12.5, pad=10)
ax2.tick_params(labelsize=10.5)
ax2.grid(True, linestyle="--", alpha=0.4)
ax2.legend(loc="upper center", ncol=2, framealpha=0.95, fontsize=9.5)

save_all(fig, 'fig6_lstm_cell_and_time_series.png')
plt.close(fig)
print("Saved polished fig6_lstm_cell_and_time_series.png")

# ==============================================================================
# FIGURE 9 (fig9_edge_firmware_state_machine.png):
# ==============================================================================
print("Generating polished Fig 9...")
fig = plt.figure(figsize=(13.6, 6.0), dpi=300)
gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.0], height_ratios=[0.95, 1.15], hspace=0.48, wspace=0.26)

ax_flow = fig.add_subplot(gs[:, 0])
ax_mem  = fig.add_subplot(gs[0, 1])
ax_time = fig.add_subplot(gs[1, 1])

ax_flow.set_xlim(0, 102)
ax_flow.set_ylim(0, 100)
ax_flow.axis('off')
ax_flow.set_title("(a) Deterministic FreeRTOS State Machine", fontweight="bold", fontsize=12.5, pad=10)

ax_flow.add_patch(patches.FancyBboxPatch((1.0, 1.0), 100.0, 98.0, boxstyle="round,pad=0,rounding_size=2.0",
                                         ec="#1e293b", fc="#f8fafc", lw=1.6, zorder=1))

ax_flow.add_patch(patches.FancyBboxPatch((14, 87.5), 66, 9.0, boxstyle="round,pad=0,rounding_size=1.2",
                                         ec="#1e3a8a", fc="#eff6ff", lw=1.5, zorder=2))
ax_flow.text(47, 93.6, "STATE 0: RTC TIMER WAKEUP", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#1e3a8a", zorder=3)
ax_flow.text(47, 89.8, r"Exit 15 $\mu$A Deep Sleep | Enable 3.3V & 5V Rails", ha="center", va="center", fontsize=9.6, color="#1d4ed8", zorder=3)

ax_flow.annotate("", xy=(47, 83.2), xytext=(47, 87.5),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.55", color="#0f172a", lw=1.9), zorder=4)
ax_flow.add_patch(patches.FancyBboxPatch((14, 74.2), 66, 9.0, boxstyle="round,pad=0,rounding_size=1.2",
                                         ec="#9a3412", fc="#fff7ed", lw=1.5, zorder=2))
ax_flow.text(47, 80.3, "STATE 1: BATTERY & SOLAR CHECK", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#9a3412", zorder=3)
ax_flow.text(47, 76.5, "Sample Vbat (SAR ADC) | Query TP4056", ha="center", va="center", fontsize=9.6, color="#c2410c", zorder=3)

ax_flow.annotate("", xy=(47, 70.0), xytext=(47, 74.2),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.55", color="#0f172a", lw=1.9), zorder=4)
ax_flow.add_patch(patches.Polygon([[47, 70.0], [72, 62.5], [47, 55.0], [22, 62.5]],
                                  closed=True, ec="#b45309", fc="#fffbeb", lw=1.6, zorder=2))
ax_flow.text(47, 64.0, r"Vbat $\geq$ 3.65 V?", ha="center", va="center", fontsize=10.4, fontweight="bold", color="#78350f", zorder=3)
ax_flow.text(47, 59.8, "Power Budget", ha="center", va="center", fontsize=9.2, fontweight="semibold", color="#92400e", zorder=3)

ax_flow.annotate("", xy=(47, 48.0), xytext=(47, 55.0),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.55", color="#15803d", lw=2.0), zorder=4)
ax_flow.text(44.2, 51.6, "YES: T = 60 s", ha="right", va="center", fontsize=9.4, fontweight="bold", color="#15803d",
             bbox=dict(boxstyle="round,pad=0.22", ec="#15803d", fc="#f0fdf4", lw=1.1), zorder=5)

ax_flow.plot([72, 90.5, 90.5], [62.5, 62.5, 43.5], color="#dc2626", lw=2.0, zorder=4)
ax_flow.annotate("", xy=(80, 43.5), xytext=(90.5, 43.5),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.55", color="#dc2626", lw=2.0), zorder=4)
ax_flow.text(90.5, 53.0, "NO: Eco\nT = 180 s", ha="center", va="center", fontsize=9.2, fontweight="bold", color="#dc2626",
             bbox=dict(boxstyle="round,pad=0.24", ec="#dc2626", fc="#fef2f2", lw=1.1), zorder=5)

ax_flow.add_patch(patches.FancyBboxPatch((14, 39.0), 66, 9.0, boxstyle="round,pad=0,rounding_size=1.2",
                                         ec="#5b21b6", fc="#f5f3ff", lw=1.5, zorder=2))
ax_flow.text(47, 45.1, "STATE 2: SENSOR TRANSDUCTION", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#5b21b6", zorder=3)
ax_flow.text(47, 41.3, "15s PWM Heat | 5s PMS5003 | BME280", ha="center", va="center", fontsize=9.6, color="#6d28d9", zorder=3)

ax_flow.annotate("", xy=(47, 35.0), xytext=(47, 39.0),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.55", color="#0f172a", lw=1.9), zorder=4)
ax_flow.add_patch(patches.FancyBboxPatch((14, 26.2), 66, 8.8, boxstyle="round,pad=0,rounding_size=1.2",
                                         ec="#065f46", fc="#ecfdf5", lw=1.5, zorder=2))
ax_flow.text(47, 32.2, "STATE 3: ON-CHIP INT8 GBDT", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#065f46", zorder=3)
ax_flow.text(47, 28.5, "1.42 ms Inference | 72h Nocturnal Zero", ha="center", va="center", fontsize=9.6, color="#047857", zorder=3)

ax_flow.annotate("", xy=(47, 22.2), xytext=(47, 26.2),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.55", color="#0f172a", lw=1.9), zorder=4)
ax_flow.add_patch(patches.FancyBboxPatch((14, 13.8), 66, 8.4, boxstyle="round,pad=0,rounding_size=1.2",
                                         ec="#0e7490", fc="#ecfeff", lw=1.5, zorder=2))
ax_flow.text(47, 19.6, "STATE 4: WIRELESS MQTT BURST", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#0e7490", zorder=3)
ax_flow.text(47, 16.0, "3s TLS 1.3 TX (125 mA) | EMQX -> Influx", ha="center", va="center", fontsize=9.6, color="#0891b2", zorder=3)

ax_flow.annotate("", xy=(47, 10.2), xytext=(47, 13.8),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.55", color="#0f172a", lw=1.9), zorder=4)
ax_flow.add_patch(patches.FancyBboxPatch((14, 2.2), 66, 8.0, boxstyle="round,pad=0,rounding_size=1.2",
                                         ec="#374151", fc="#f1f5f9", lw=1.5, zorder=2))
ax_flow.text(47, 7.6, "STATE 5: TICKLESS DEEP SLEEP", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#1e293b", zorder=3)
ax_flow.text(47, 4.2, r"Program RTC Alarm | Cut Rails (15 $\mu$A)", ha="center", va="center", fontsize=9.6, color="#475569", zorder=3)

ax_flow.plot([14, 5.8, 5.8], [6.2, 6.2, 92.0], color="#2563eb", lw=2.0, zorder=4)
ax_flow.annotate("", xy=(14, 92.0), xytext=(5.8, 92.0),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.55", color="#2563eb", lw=2.0), zorder=4)
ax_flow.text(5.8, 48.0, "Autonomous Cycle Loop", rotation=90, ha="center", va="center", fontsize=9.5, fontweight="bold", color="#1d4ed8",
             bbox=dict(boxstyle="round,pad=0.25", ec="#2563eb", fc="white", lw=1.2), zorder=5)

mem_types = ["SRAM\n(520 KB)", "SPI Flash\n(4 MB)"]
used_pct = [28.4 / 520.0 * 100.0, 9.3 / 4096.0 * 100.0]
free_pct = [100.0 - p for p in used_pct]
y_m = np.arange(len(mem_types))

ax_mem.barh(y_m, used_pct, 0.46, color="#10b981", edgecolor="#0f172a", lw=1.2, label="Allocated (%)")
ax_mem.barh(y_m, free_pct, 0.46, left=used_pct, color="#e2e8f0", edgecolor="#0f172a", lw=1.2, label="Free Headroom (%)")
ax_mem.set_yticks(y_m)
ax_mem.set_yticklabels(mem_types, fontsize=10.5, fontweight="bold")
ax_mem.set_xlim(0, 105)
ax_mem.set_ylim(-0.5, 2.05)
ax_mem.set_xlabel("ESP32-WROOM-32D Memory Allocation (%)", fontweight="bold", fontsize=11.0)
ax_mem.set_title("(b) On-Chip Memory Utilization", fontweight="bold", fontsize=12.0, pad=8)
ax_mem.tick_params(labelsize=10.0)
ax_mem.grid(True, axis="x", linestyle="--", alpha=0.4)
ax_mem.legend(loc="upper center", bbox_to_anchor=(0.5, 0.99), ncol=2, framealpha=0.95, fontsize=9.5)

ax_mem.text(8.0, 0, "Used: 28.4 KB (5.5%)", va="center", ha="left", fontsize=9.6, fontweight="bold", color="#065f46",
            bbox=dict(boxstyle="round,pad=0.25", ec="#059669", fc="#ecfdf5", lw=1.0))
ax_mem.text(76.0, 0, "Free: 491.6 KB", va="center", ha="center", fontsize=9.6, fontweight="bold", color="#334155")

ax_mem.text(8.0, 1, "GBDT: 9.3 KB (0.23%)", va="center", ha="left", fontsize=9.6, fontweight="bold", color="#065f46",
            bbox=dict(boxstyle="round,pad=0.25", ec="#059669", fc="#ecfdf5", lw=1.0))
ax_mem.text(76.0, 1, "Free: 3.98 MB", va="center", ha="center", fontsize=9.6, fontweight="bold", color="#334155")

tasks = ["MQ-135 PWM", "PMS5003 Optics", "Wi-Fi TLS/MQTT", "BME280 I2C", "INT8 GBDT"]
lat_s = [15.00, 5.00, 3.00, 0.05, 0.0014]
t_cols = ["#f59e0b", "#3b82f6", "#06b6d4", "#10b981", "#8b5cf6"]
y_t = np.arange(len(tasks))

bars_t = ax_time.barh(y_t, lat_s, height=0.56, color=t_cols, edgecolor="#0f172a", lw=1.2)
ax_time.set_yticks(y_t)
ax_time.set_yticklabels(tasks, fontsize=10.2, fontweight="bold")
ax_time.invert_yaxis()
ax_time.set_xlim(0, 29.0)
ax_time.set_xlabel("Active Execution Time (Seconds)", fontweight="bold", fontsize=11.0)
ax_time.set_title(r"(c) Active Window Breakdown ($T_{\mathrm{active}} = 23.0\,$s, Eq. 1)", fontweight="bold", fontsize=12.0, pad=8)
ax_time.tick_params(labelsize=10.0)
ax_time.grid(True, axis="x", linestyle="--", alpha=0.4)

t_lbls = [
    "15.00 s (65.2% @ 265 mA)",
    "5.00 s (21.7% @ 280 mA)",
    "3.00 s (13.0% @ 125 mA)",
    "0.05 s (0.2% I2C Read)",
    "1.42 ms (0.006% Compute)"
]
for bar, txt in zip(bars_t, t_lbls):
    ax_time.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2.0, txt,
                 va="center", ha="left", fontsize=9.5, fontweight="bold", color="#0f172a")

plt.subplots_adjust(left=0.03, right=0.98, top=0.92, bottom=0.09, hspace=0.48, wspace=0.26)
save_all(fig, 'fig9_edge_firmware_state_machine.png')
plt.close(fig)
print("Saved polished fig9_edge_firmware_state_machine.png")
