"""
Script: plot_2_subplots_each_fig.py
Descrizione:
    Legge un file CSV con 10 colonne numeriche e genera 5 figure,
    ognuna con 2 grafici uno sopra l'altro (1 colonna per grafico).
    - Ogni riga rappresenta un campione preso ogni 18 secondi.

Autore: [il tuo nome]
Data: 2025-11-13
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ================================================================
# CONFIGURAZIONE
# ================================================================
CSV_PATH = "ris1far/bio/reward/split 0.9\Rsplit 0.001/uptake_file0.csv"
TIME_STEP = 18  # secondi tra un campione e l'altro
# ================================================================

# --- Lettura file CSV ---
if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"File non trovato: {CSV_PATH}")

df = pd.read_csv(CSV_PATH)

# Mantieni solo colonne numeriche
numeric_df = df.select_dtypes(include=[float, int])
if numeric_df.shape[1] < 10:
    raise ValueError(
        f"Il file deve avere almeno 10 colonne numeriche, trovate {numeric_df.shape[1]}"
    )

# --- Creazione asse temporale ---
num_points = len(numeric_df)
time = np.arange(0, num_points * TIME_STEP, TIME_STEP)

# --- Colori e label ---
colors = ['aqua', 'magenta']
labels = ['Nitrogen', 'Phosphorus']

# ================================================================
# CREAZIONE DELLE 5 FIGURE (2 subplot verticali ciascuna)
# ================================================================
for i in range(5):
    fig, axes = plt.subplots(
        2, 1,
        figsize=(10, 10),   # 2 grafici da (10,5)
        sharex=True
    )

    for j in range(2):
        col_idx = i * 2 + j

        axes[j].plot(
            time,
            numeric_df.iloc[:, col_idx],
            color=colors[j],
            linewidth=2,
            label=f"{labels[j]}"
        )

        axes[j].grid(True, linestyle="--", alpha=0.5)
        axes[j].legend(prop={'weight': 'bold', 'size': 15})

        axes[j].tick_params(axis='both', labelsize=15)
        for label in axes[j].get_xticklabels() + axes[j].get_yticklabels():
            label.set_fontweight('bold')

    # Etichette comuni
    axes[1].set_xlabel("Time (s)", fontsize=15, fontweight='bold')

    plt.tight_layout(pad=2.0)
    plt.show()
