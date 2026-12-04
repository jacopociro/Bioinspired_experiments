"""
Script: plot_ratio_two_columns_over_time.py
Descrizione:
    Legge 6 file CSV (3 coppie) e plottare nel tempo
    il rapporto colonna1 / colonna2 per ciascuna coppia.
    - 1 punto ogni 18 secondi
    - 3 linee con stesso colore ma stili diversi
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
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
# ================================================================

# Stili linea (stesso colore)
line_styles = ["-", "--", ":"]
color = "darkorange"

labels = [
    "Equal Sharing U0Q3",
    "Reward U3Q1",
    "Reward U2Q3",
]

# ================================================================
# FUNZIONE DI CALCOLO RAPPORTO
# ================================================================
def calcola_ratio(file_a, file_b):
    df_a = pd.read_csv(file_a)
    df_b = pd.read_csv(file_b)

    num_a = df_a.select_dtypes(include=[float, int])
    num_b = df_b.select_dtypes(include=[float, int])

    # Colonne pari / dispari
    sum_even = num_a.iloc[:, ::2].sum(axis=1)
    sum_odd  = num_a.iloc[:, 1::2].sum(axis=1)

    col1 = sum_even + num_b.iloc[:, 0]
    col2 = sum_odd  + num_b.iloc[:, 1]

    ratio = np.where(col2 != 0, col1 / col2, np.nan)
    return ratio

# ================================================================
# PLOT
# ================================================================
fig, ax = create_standard_axes()

for path_a, path_b, style, label in zip(
    CSV_PATHS_A, CSV_PATHS_B, line_styles, labels
):
    if not os.path.exists(path_a) or not os.path.exists(path_b):
        raise FileNotFoundError(f"Manca uno dei file: {path_a}, {path_b}")

    ratio = calcola_ratio(path_a, path_b)

    time = np.arange(len(ratio)) * TIME_STEP

    plt.plot(
        time,
        ratio,
        linestyle=style,
        color=color,
        linewidth=2,
        label=label
    )

# ================================================================
# STILE GRAFICO
# ================================================================
plt.xlabel("Time (s)", fontsize=15, fontweight='bold')
plt.ylabel("Stoichiometric Ratio", fontsize=15, fontweight='bold')
plt.grid(True, linestyle="--", alpha=0.5)

plt.legend(prop={'weight': 'bold', 'size': 15}, loc='upper right')
plt.xticks(fontsize=15, fontweight='bold')
plt.yticks(fontsize=15, fontweight='bold')

plt.tight_layout(pad=2.0)
plt.show()
