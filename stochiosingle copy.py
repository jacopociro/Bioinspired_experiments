import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from matplotlib.gridspec import GridSpec

# ================================================================
# CONFIGURAZIONE
# ================================================================
CSV_PATHS_A = [
    "stochi_data/equidistant/central_s0_rs0.001.csv",
    "stochi_data/ris1far/reward_s0.9_rs0.001.csv",
    "stochi_data/ris2far/reward_s0.5_rs0.01.csv",
]

CSV_PATHS_B = [
    "stochi_data1/equidistant/central_s0_rs0.001.csv",
    "stochi_data1/ris1far/reward_s0.9_rs0.001.csv",
    "stochi_data1/ris2far/reward_s0.5_rs0.01.csv",
]

TIME_STEP = 18  # secondi

labels = [
    "Equal Sharing U0Q3",
    "Reward U3Q1",
    "Reward U2Q3",
]

line_styles = ["-", "--", ":"]
color = "darkorange"

Y_LOW = (-5, 15)     # parte bassa
TOP_DELTA = 5    # ampiezza zoom in alto

# ================================================================
# FUNZIONE RAPPORTO
# ================================================================
def calcola_ratio(file_a, file_b):
    df_a = pd.read_csv(file_a)
    df_b = pd.read_csv(file_b)

    num_a = df_a.select_dtypes(include=[float, int])
    num_b = df_b.select_dtypes(include=[float, int])

    sum_even = num_a.iloc[:, ::2].sum(axis=1)
    sum_odd  = num_a.iloc[:, 1::2].sum(axis=1)

    col1 = sum_even + num_b.iloc[:, 0]
    col2 = sum_odd  + num_b.iloc[:, 1]

    return np.where(col2 != 0, col1 / col2, np.nan)

# ================================================================
# CALCOLO DATI + MASSIMO GLOBALE
# ================================================================
ratios = []

for a, b in zip(CSV_PATHS_A, CSV_PATHS_B):
    if not os.path.exists(a) or not os.path.exists(b):
        raise FileNotFoundError(f"Manca uno dei file: {a}, {b}")

    ratios.append(calcola_ratio(a, b))

global_max = np.nanmax(np.concatenate(ratios))

# ================================================================
# FIGURA CON ASSE Y SPEZZATO
# ================================================================
fig = plt.figure(figsize=(10, 6))
gs = GridSpec(
    2, 1,
    height_ratios=[1, 2],
    hspace=0.05,
    left=0.12,
    right=0.95,
    bottom=0.15,
    top=0.95
)

ax_top = fig.add_subplot(gs[0])
ax_bottom = fig.add_subplot(gs[1], sharex=ax_top)

# ================================================================
# PLOT
# ================================================================
for ratio, style, label in zip(ratios, line_styles, labels):
    t = np.arange(len(ratio)) * TIME_STEP

    ax_top.plot(t, ratio, linestyle=style, color=color, linewidth=2)
    ax_bottom.plot(t, ratio, linestyle=style, color=color, linewidth=2, label=label)

# ================================================================
# LIMITI Y
# ================================================================
ax_bottom.set_ylim(*Y_LOW)
ax_top.set_ylim(global_max - TOP_DELTA, global_max + 0.5)

# ================================================================
# STACCO VISIVO ASSE
# ================================================================
ax_top.spines["bottom"].set_visible(False)
ax_bottom.spines["top"].set_visible(False)

ax_top.tick_params(labeltop=False)
ax_bottom.xaxis.tick_bottom()

d = 0.01
kwargs = dict(color="k", clip_on=False)

ax_top.plot((-d, +d), (-d, +d), transform=ax_top.transAxes, **kwargs)
ax_top.plot((1-d, 1+d), (-d, +d), transform=ax_top.transAxes, **kwargs)

ax_bottom.plot((-d, +d), (1-d, 1+d), transform=ax_bottom.transAxes, **kwargs)
ax_bottom.plot((1-d, 1+d), (1-d, 1+d), transform=ax_bottom.transAxes, **kwargs)

# ================================================================
# STILE
# ================================================================
ax_bottom.set_xlabel("Time (s)", fontsize=15, fontweight="bold")
ax_bottom.set_ylabel("Stoichiometric Ratio", fontsize=15, fontweight="bold")

ax_bottom.grid(True, linestyle="--", alpha=0.5)
ax_top.grid(True, linestyle="--", alpha=0.3)

ax_bottom.legend(prop={"weight": "bold", "size": 15}, loc="upper right")

for ax in (ax_top, ax_bottom):
    ax.tick_params(labelsize=15)
    for lab in ax.get_yticklabels():
        lab.set_fontweight("bold")

ax_top.tick_params(axis='x', which='both', bottom=False, top=False, labelbottom=False)
for tick in ax_bottom.get_xticklabels():
    tick.set_fontweight('bold')
    tick.set_fontsize(15)

plt.show()
