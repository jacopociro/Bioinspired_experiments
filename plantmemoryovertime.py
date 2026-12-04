"""
Script: plot_2_columns.py
Descrizione:
    Legge un file CSV con 2 colonne numeriche e genera un grafico
    che visualizza entrambe le colonne nel tempo.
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
CSV_PATH = "Ris2far/bio/source-sink\split 0.1\Rsplit 0.001/resources_file0.csv"  # <--- inserisci qui il percorso del tuo file CSV
TIME_STEP = 18  # secondi tra un campione e l'altro
# ================================================================

# --- Lettura file CSV ---
if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"File non trovato: {CSV_PATH}")

df = pd.read_csv(CSV_PATH)

# Mantieni solo colonne numeriche
numeric_df = df.select_dtypes(include=[float, int])
if numeric_df.shape[1] != 2:
    raise ValueError(f"Il file deve avere esattamente 2 colonne numeriche, trovate {numeric_df.shape[1]}")

# --- Creazione asse temporale ---
num_points = len(numeric_df)
time = np.arange(0, num_points * TIME_STEP, TIME_STEP)

# --- Colori e etichette ---
colors = ['aqua', 'magenta']
labels_template = ['Nitrogen', 'Phosphorus']

# --- Creazione del grafico ---
plt.figure(figsize=(10, 5))
for j, col_name in enumerate(numeric_df.columns):
    plt.plot(time, numeric_df[col_name], color=colors[j], linewidth=2, label=labels_template[j])

#plt.title("Memory over time for plant")
plt.xlabel("Time (s)", fontsize=15, fontweight='bold')
#plt.ylabel("Quantity", fontsize=15, fontweight='bold')
plt.grid(True, linestyle="--", alpha=0.5)
plt.legend(prop={'weight': 'bold', 'size' : 15})
plt.tight_layout(pad=2.0)
plt.xticks(fontsize=15, fontweight='bold')
plt.yticks(fontsize=15, fontweight='bold')
plt.show()
