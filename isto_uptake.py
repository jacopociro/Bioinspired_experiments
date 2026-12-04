"""
Script: grouped_mean_variance_hist_and_temporal.py

Descrizione:
    - Legge CSV organizzati in 4 gruppi (3,3,1,3)
    - Ogni CSV ha 10 colonne numeriche
    - Colonne dispari  -> Nitrogen
    - Colonne pari     -> Phosphorus

    PARTE 1:
        Istogrammi delle medie (per riga di csv_files)
        con baffi di deviazione standard

    PARTE 2:
        Evoluzione temporale delle stesse medie
        con area grigia = ± deviazione standard
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from matplotlib.ticker import ScalarFormatter
from matplotlib.gridspec import GridSpec

def create_standard_axes():
    fig = plt.figure(figsize=(10, 5))
    gs = GridSpec(
        1, 1,
        left=0.12,
        right=0.95,
        bottom=0.15,
        top=0.95
    )
    ax = fig.add_subplot(gs[0])
    return fig, ax

formatter = ScalarFormatter(useMathText=False)
formatter.set_scientific(True)
formatter.set_powerlimits((0, 0))  # <-- SEMPRE scientifica




# ============================================================
# CONFIGURAZIONE
# ============================================================

CSV_DIR = "isto_data_uptake/ris2far"
TIME_STEP = 18  # secondi

csv_files = [
    [  # Reward (3x3)
        ["reward_s0.1_rs0.001.csv", "reward_s0.1_rs0.005.csv", "reward_s0.1_rs0.01.csv"],
        ["reward_s0.5_rs0.001.csv", "reward_s0.5_rs0.005.csv", "reward_s0.5_rs0.01.csv"],
        ["reward_s0.9_rs0.001.csv", "reward_s0.9_rs0.005.csv", "reward_s0.9_rs0.01.csv"],
    ],
    [  # Source–Sink (3x3)
        ["source_s0.1_rs0.001.csv", "source_s0.1_rs0.005.csv", "source_s0.1_rs0.01.csv"],
        ["source_s0.5_rs0.001.csv", "source_s0.5_rs0.005.csv", "source_s0.5_rs0.01.csv"],
        ["source_s0.9_rs0.001.csv", "source_s0.9_rs0.005.csv", "source_s0.9_rs0.01.csv"],
    ],
    [  # Equal Sharing (3)
        ["central_s0_rs0.001.csv", "central_s0_rs0.005.csv", "central_s0_rs0.01.csv"]
    ],
    [  # No Redistribution (3)
        ["up_s0.1_rs0.csv"],
        ["up_s0.5_rs0.csv"],
        ["up_s0.9_rs0.csv"]
    ]
    [
        [""pathmin_s0_rs0.csv""]
    ]
]

group_labels = ["Reward", "Source–Sink", "Equal Sharing", "No Redistribution", "Fixed Priority"]
group_colors = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:Purple"]

# ============================================================
# FUNZIONI
# ============================================================

def load_numeric_csv(path):
    df = pd.read_csv(path)
    num = df.select_dtypes(include=[float, int])
    if num.shape[1] < 10:
        raise ValueError(f"{path} deve avere almeno 10 colonne numeriche")
    return num

def odd_even_sums(numeric_df):
    odd = numeric_df.iloc[:, ::2].sum(axis=1)    # Nitrogen
    even = numeric_df.iloc[:, 1::2].sum(axis=1) # Phosphorus
    return odd.values, even.values

# ============================================================
# PARTE 1 — MEDIE E VARIANZE (ISTOGRAMMI)
# ============================================================

odd_means, odd_stds = [], []
even_means, even_stds = [], []

for group in csv_files:
    for row in group:
        odd_vals, even_vals = [], []

        for file in row:
            path = os.path.join(CSV_DIR, file)
            num = load_numeric_csv(path)
            odd, even = odd_even_sums(num)
            odd_vals.append(odd.sum())
            even_vals.append(even.sum())

        odd_vals = np.array(odd_vals)
        even_vals = np.array(even_vals)

        odd_means.append(odd_vals.mean())
        odd_stds.append(odd_vals.std())

        even_means.append(even_vals.mean())
        even_stds.append(even_vals.std())

def plot_histogram(means, stds, ylabel):
    fig, ax = create_standard_axes()

    group_sizes = [3,3,1,3]
    bar_width = 1.0
    spacing = 2.0

    x_all = []
    current_x = 0
    idx = 0
    handles = []

    for g, size in enumerate(group_sizes):
        xs = current_x + np.arange(size) * bar_width
        bars = ax.bar(
            xs,
            means[idx:idx+size],
            yerr=stds[idx:idx+size],
            capsize=6,
            color=group_colors[g],
            edgecolor="black",
            width=bar_width
        )
        handles.append(bars[0])
        x_all.extend(xs)
        current_x = xs[-1] + bar_width + spacing
        idx += size
    xticklabels = []
    for g_idx, group in enumerate(csv_files):   
        for r_idx in range(len(group)):
            xticklabels.append(f"U{r_idx+1}")
    ax.set_xticks(x_all)
    ax.set_xticklabels(xticklabels, rotation=45, fontsize=15, fontweight='bold')
    ax.set_ylabel(ylabel, fontsize=15, fontweight="bold")
    if CSV_DIR == "isto_data_uptake/equidistant":
        ax.legend(handles, group_labels, prop={'weight':'bold','size':15}, loc = 'lower right')
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.yaxis.set_major_formatter(formatter)
    
    plt.xticks(fontsize=15, fontweight="bold")
    plt.yticks(fontsize=15, fontweight="bold")
    plt.tight_layout(pad=2.0)
    plt.show()

plot_histogram(odd_means, odd_stds, "Total Nitrogen Uptake $[\\frac{\\mu molN}{gFW}]$")
plot_histogram(even_means, even_stds, "Total Phosphorus Uptake $[\\frac{\\mu molP}{gFW}]$")

# ============================================================
# PARTE 2 — EVOLUZIONE TEMPORALE (SOLO 3 CASI SELEZIONATI)
# ============================================================
# ============================================================
# CONFIGURAZIONE
# ============================================================
# Cartella CSV


# File da plottare
TEMPORAL_FILE = os.path.join(CSV_DIR, "reward_s0.9_rs0.001.csv")  # <-- cambia qui il file

TIME_STEP = 18  # secondi tra un campione e l'altro

# Colori
ODD_COLOR = "aqua"
EVEN_COLOR = "magenta"

# ============================================================
# FUNZIONI AUSILIARIE
# ============================================================
def load_numeric_csv(path):
    """Legge solo colonne numeriche dal CSV e restituisce un ndarray."""
    import pandas as pd
    df = pd.read_csv(path)
    numeric_df = df.select_dtypes(include=[float, int])
    return numeric_df.values

def odd_even_sums(data):
    """Restituisce due array: somme colonne dispari e colonne pari per ogni riga."""
    odd = data[:, ::2].sum(axis=1)
    even = data[:, 1::2].sum(axis=1)
    return odd, even

# ============================================================
# CARICAMENTO DEL FILE
# ============================================================
data = load_numeric_csv(TEMPORAL_FILE)
odd_series, even_series = odd_even_sums(data)
time = np.arange(len(odd_series)) * TIME_STEP

# ============================================================
# PLOT TEMPORALE
# ============================================================
import matplotlib.pyplot as plt

fig, ax = create_standard_axes()

plt.plot(time, odd_series, color=ODD_COLOR, linewidth=2, label="Nitrogen")
plt.plot(time, even_series, color=EVEN_COLOR, linewidth=2, label="Phosphorus")

plt.xlabel("Time (s)", fontsize=15, fontweight="bold")
plt.ylabel("Uptake $[\\frac{\\mu mol}{gFW}]$", fontsize=15, fontweight="bold")
if CSV_DIR == "isto_data_uptake/equidistant":
    plt.legend(prop={'weight':'bold','size':15}, loc = 'lower right')
plt.grid(linestyle="--", alpha=0.4)

plt.xticks(fontsize=15, fontweight="bold")
plt.yticks(fontsize=15, fontweight="bold")
plt.tight_layout(pad=2.0)
plt.show()


