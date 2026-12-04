"""
Script: grouped_histogram_last_values_v8.py
Descrizione:
    Legge l'ULTIMO valore numerico da vari file CSV distinti:
      - Gruppo 1: 3x3 colonne (9 CSV)
      - Gruppo 2: 3x3 colonne (9 CSV)
      - Gruppo 3: 3 colonne
      - Gruppo 4: 3 colonne
    Genera un istogramma con:
      • colonne larghe e adiacenti nello stesso gruppo
      • linee grigio chiare tra colonne dello stesso gruppo
      • spazio maggiore tra gruppi
      • etichette su tutte le colonne col valore massimo
      • evidenziazione delle colonne massime (bordo rosso e colore accentuato)
      • zoom automatico sui valori > 8
Autore: [il tuo nome]
Data: 2025-11-13
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

# === CONFIGURAZIONE ===
CSV_DIR = "isto_data/ris2far"  # <-- MODIFICA QUESTO PERCORSO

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

# Struttura dei gruppi
csv_files = [
    [  # Gruppo 1: 3x3 colonne
        ["reward_s0.1_rs0.001.csv", "reward_s0.1_rs0.005.csv", "reward_s0.1_rs0.01.csv"],
        ["reward_s0.5_rs0.001.csv", "reward_s0.5_rs0.005.csv", "reward_s0.5_rs0.01.csv"],
        ["reward_s0.9_rs0.001.csv", "reward_s0.9_rs0.005.csv", "reward_s0.9_rs0.01.csv"],
    ],
    [  # Gruppo 2: 3x3 colonne
        ["source_s0.1_rs0.001.csv", "source_s0.1_rs0.005.csv", "source_s0.1_rs0.01.csv"],
        ["source_s0.5_rs0.001.csv", "source_s0.5_rs0.005.csv", "source_s0.5_rs0.01.csv"],
        ["source_s0.9_rs0.001.csv", "source_s0.9_rs0.005.csv", "source_s0.9_rs0.01.csv"],
    ],
    [  # Gruppo 3: 3 colonne
        ["central_s0_rs0.001.csv", "central_s0_rs0.005.csv", "central_s0_rs0.01.csv"]
    ],
    [  # Gruppo 4: 3 colonne
        ["up_s0.1_rs0.csv"], 
        ["up_s0.5_rs0.csv"],
        ["up_s0.9_rs0.csv"]
    ],
    [   # gruppo 5, 1 colonna
        ["pathmin_s0_rs0.csv"]
    ]
]

GRAPH_TITLE = "Total Starch System Accumulation"
XLABEL = "Case study"
YLABEL = "Starch Accumulation $[\\frac{\\mu molC_{8}}{gFW}]$"
ZOOM_THRESHOLD = 9  # soglia zoom automatico

# === FUNZIONE DI LETTURA ===
def get_last_value_from_csv(path: str) -> float:
    """Restituisce l'ultimo valore numerico nel file CSV."""
    df = pd.read_csv(path)
    numeric_df = df.select_dtypes(include=[float, int])
    if numeric_df.empty:
        raise ValueError(f"Nessun dato numerico trovato in {path}")
    return float(numeric_df.iloc[-1].values[-1])

# === LETTURA DEI DATI ===
group_last_values = []
for group in csv_files:
    vals = []
    for row in group:
        for filename in row:
            path = os.path.join(CSV_DIR, filename)
            if not os.path.exists(path):
                raise FileNotFoundError(f"File non trovato: {path}")
            vals.append(get_last_value_from_csv(path))
    group_last_values.append(vals)

# ============================================================
#   PRIMO GRAFICO: MEDIE + VARIANZA (STESSA STRUTTURA DEL SECONDO)
# ============================================================

mean_values = []
variance_values = []
mean_labels = []

for group_idx, group in enumerate(csv_files):
    # ignora il gruppo 4

    for row_idx, row in enumerate(group):
        row_vals = []

        for filename in row:
            path = os.path.join(CSV_DIR, filename)
            row_vals.append(get_last_value_from_csv(path))

        row_vals = np.array(row_vals)

        mean_values.append(row_vals.mean())
        variance_values.append(row_vals.var())
        if group_idx ==2:
            row_idx = -1
        
        mean_labels.append(f"U{row_idx+1}")
mean_values = np.array(mean_values)
# ------------------------------------------------------------
#   PLOT SECONDO ISTOGRAMMA
# ------------------------------------------------------------
fig, ax = create_standard_axes()

# struttura gruppi: 3 + 3 + 1 + 3
n1, n2, n3, n4, n5 = 3, 3, 1, 3, 1
group_sizes = [n1, n2, n3, n4, n5]
group_labels = ["Reward", "Source-Sink", "Equal Sharing", "No Redistribution"]

bar_width = 1.0
group_spacing = 2.0

n1, n2, n3, n4 = 3, 3, 1, 3
x = []
x_groups = []   # utile se in futuro vuoi label dei gruppi
current_x = 0

for g_size in group_sizes:
    x_group = current_x + np.arange(g_size) * bar_width
    x.extend(x_group)
    x_groups.append(x_group)

    # spostamento al gruppo successivo (UNA SOLA VOLTA)
    current_x = x_group[-1] + bar_width + group_spacing

x = np.array(x)

colors = (
    ["tab:blue"] * n1 +
    ["tab:orange"] * n2 +
    ["tab:green"] * n3 +
    ["tab:red"] * n4 +
    ["tab:purple"] * n5
)

# valore massimo globale
max_mean = np.max(mean_values)

bars = ax.bar(
    x,
    mean_values,
    yerr=np.sqrt(variance_values),
    capsize=6,
    color=colors,
    width=bar_width,
    edgecolor="black",
    linewidth=1.0,
    zorder=3
)

# === evidenzia e label SOLO sul massimo ===
for xi, bar, val in zip(x, bars, mean_values):
    if np.isclose(val, max_mean):
        bar.set_edgecolor("red")
        bar.set_linewidth(2.5)

        ax.text(
            xi,
            val + val * 0.02,
            f"{val:.2f}",
            ha="center",
            va="bottom",
            fontsize=15,
            fontweight="bold",
            color="black"
        )

# === label dei gruppi ===
# y_group_label = max_mean * 1.08
# for label, xg in zip(group_labels, x_groups):
#     ax.text(
#         xg.mean(),
#         y_group_label,
#         label,
#         ha="center",
#         va="bottom",
#         fontsize=15,
#         fontweight="bold"
#     )

# assi
ax.set_xticks(x)
ax.set_xticklabels(mean_labels, rotation=45, fontsize=15, fontweight='bold')
ax.set_ylabel(YLABEL, fontsize=15, fontweight='bold')

ax.grid(axis="y", linestyle="--", alpha=0.4)

# legenda
import matplotlib.patches as mpatches
legend_patches = [
    mpatches.Patch(color="tab:blue",   label="Reward"),
    mpatches.Patch(color="tab:orange", label="Source-Sink"),
    mpatches.Patch(color="tab:green",  label="Equal Sharing"),
    mpatches.Patch(color="tab:red",    label="No Redistribution"),
    mpatches.Patch(color="tab:purple", label="Fixed Priority"),
]
if CSV_DIR == 'isto_data/equidistant':
    ax.legend(
        handles=legend_patches,
        loc="lower right",
        prop={'weight': 'bold', 'size': 15}
    )

ax.set_ylim(bottom=0, top=max_mean * 1.18)

plt.tight_layout(pad=2.0)
plt.xticks(fontsize=15, fontweight='bold')
plt.yticks(fontsize=15, fontweight='bold')
plt.show()
