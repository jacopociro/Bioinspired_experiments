"""
Script: plot_2_columns_each_fig.py
Descrizione:
    Legge un file CSV con 10 colonne numeriche e genera 5 grafici,
    ognuno con 2 colonne consecutive plottate nel tempo.
    - Ogni riga rappresenta un campione preso ogni 18 secondi.

Autore: [il tuo nome]
Data: 2025-11-13
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from matplotlib.ticker import ScalarFormatter

formatter = ScalarFormatter(useMathText=False)
formatter.set_scientific(True)
formatter.set_powerlimits((0, 0))  # <-- SEMPRE scientifica
# ================================================================
# CONFIGURAZIONE
# ================================================================
CSV_PATH = "equidistant\central\Rsplit 0.001/root_mem_file0.csv"  # <--- inserisci qui il percorso del tuo file CSV
CSV_PATH1 = "equidistant\central\Rsplit 0.001//p_file0.csv"
TIME_STEP = 18  # secondi tra un campione e l'altro
# ================================================================

# --- Lettura file CSV ---
if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"File non trovato: {CSV_PATH}")
if not os.path.exists(CSV_PATH1):
    raise FileNotFoundError(f"File non trovato: {CSV_PATH1}")
df = pd.read_csv(CSV_PATH)
df1 = pd.read_csv(CSV_PATH1)
# Mantieni solo colonne numeriche
numeric_df = df.select_dtypes(include=[float, int])
if numeric_df.shape[1] < 10:
    raise ValueError(f"Il file deve avere almeno 10 colonne numeriche, trovate {numeric_df.shape[1]}")
numeric_df1 = df1.select_dtypes(include=[float, int])
if numeric_df1.shape[1] < 10:
    raise ValueError(f"Il file deve avere almeno 10 colonne numeriche, trovate {numeric_df1.shape[1]}")
# --- Creazione asse temporale ---
num_points = len(numeric_df)
time = np.arange(0, num_points * TIME_STEP, TIME_STEP)
num_points1 = len(numeric_df1)
time1 = np.arange(0, num_points1 * TIME_STEP, TIME_STEP)
if len(time) > len(time1):
    time = time1
# --- Colori e etichette ---
colors = ['aqua', 'magenta']
labels_template = ['Nitrogen', 'Phosphorus']
ax_template = ['Memory', 'Priority']
# --- Creazione dei 5 grafici ---
# --- Creazione dei 5 grafici con doppio asse Y ---
for i in range(5):
    col_start = i * 2
    col_end = col_start + 2
    cols = numeric_df.iloc[:, col_start:col_end]
    cols1 = numeric_df1.iloc[:, col_start:col_end]

    fig, ax_left = plt.subplots(figsize=(10, 5))
    ax_right = ax_left.twinx()  # secondo asse Y

    # =========================
    # Colonna 1 → asse sinistro
    # =========================
    for j, col_name in enumerate(cols.columns):
        ax_left.plot(
            time,
            cols.iloc[:, j],
            color=colors[j],
            linewidth=2,
            label=f"{labels_template[j]} (Memory)"
        )

    ax_left.set_ylabel(
        ax_template[0],
        fontsize=15,
        fontweight='bold',
    )
    ax_left.tick_params(axis='y')

    # =========================
    # Colonna 2 → asse destro
    # =========================
    for j1, col_name in enumerate(cols1.columns):
        ax_right.plot(
            time,
            cols1.iloc[:, j1],
            color=colors[j1],
            linewidth=2,
            linestyle='--',
            label=f"{labels_template[j1]} (Priority)"
        )

    ax_right.set_ylabel(
        ax_template[1],
        fontsize=15,
        fontweight='bold',
    )
    ax_right.tick_params(axis='y')

    # =========================
    # Asse X e stile generale
    # =========================
    ax_left.set_xlabel("Time (s)", fontsize=15, fontweight='bold')
    ax_left.grid(True, linestyle="--", alpha=0.5)
    # =========================
    # Tick in GRASSETTO (X + Y SX + Y DX)
    # =========================
    for tick in ax_left.get_xticklabels():
        tick.set_fontsize(15)
        tick.set_fontweight('bold')

    for tick in ax_left.get_yticklabels():
        tick.set_fontsize(15)
        tick.set_fontweight('bold')

    for tick in ax_right.get_yticklabels():
        tick.set_fontsize(15)
        tick.set_fontweight('bold')
    # =========================
    # Legenda combinata
    # =========================
    lines_left, labels_left = ax_left.get_legend_handles_labels()
    lines_right, labels_right = ax_right.get_legend_handles_labels()
    ax_left.legend(
        lines_left + lines_right,
        labels_left + labels_right,
        prop={'weight': 'bold', 'size': 15},
        loc="center left"
    )


    ax_left.tick_params(axis='y', labelsize=15)
    ax_right.tick_params(axis='y', labelsize=15)
    ax_left.yaxis.set_major_formatter(formatter)
    plt.tight_layout(pad=2.0)
    plt.show()

