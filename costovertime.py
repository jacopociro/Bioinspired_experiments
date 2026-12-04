"""
Script: plot_interpolated_lines_over_time.py
Descrizione:
    Legge un file CSV con 4 colonne numeriche e plottare
    le loro evoluzioni nel tempo.
    - Ogni riga del CSV rappresenta una misura presa ogni 18 secondi.
    - Le colonne rappresentano 4 variabili distinte.
    - I valori vengono interpolati per ottenere linee continue e fluide.

Autore: [il tuo nome]
Data: 2025-11-13
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d
import os
from matplotlib.ticker import ScalarFormatter

formatter = ScalarFormatter(useMathText=False)
formatter.set_scientific(True)
formatter.set_powerlimits((0, 0)) 
# ================================================================
# CONFIGURAZIONE - MODIFICA QUI
# ================================================================
CSV_PATH = "isto_data2/ris1far/reward_s0.5_rs0.01.csv"  # <--- INSERISCI QUI IL PERCORSO DEL TUO FILE CSV
TIME_STEP = 18  # secondi tra una misura e la successiva
# ================================================================

# --- Caricamento file ---
if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"File non trovato: {CSV_PATH}")

df = pd.read_csv(CSV_PATH)

# Mantieni solo le colonne numeriche
numeric_df = df.select_dtypes(include=[float, int])
if numeric_df.shape[1] < 4:
    raise ValueError(f"Il file deve contenere almeno 4 colonne numeriche, trovate {numeric_df.shape[1]}")

# --- Generazione asse temporale ---
num_points = len(numeric_df)
time_original = np.arange(0, num_points * TIME_STEP, TIME_STEP)

# --- Creazione asse interpolato ---
time_interp = np.linspace(0, time_original[-1], 500)  # 500 punti per una curva fluida

# --- Interpolazione di ciascuna colonna ---
plt.figure(figsize=(10, 5))
colors = ['tab:blue',"peru" , "saddlebrown", "sandybrown"]
labels = ['Total', 'Uptake', 'Growth', 'Maintenance']

for i in range(4):
    y = numeric_df.iloc[:, i].values
    interp_func = interp1d(time_original, y, kind='cubic')  # interpolazione cubica
    y_interp = interp_func(time_interp)
    if i == 0 or i == 3:
        pass
    else:
        plt.plot(time_interp, y_interp, color=colors[i], label=labels[i], linewidth=2)

# --- Personalizzazione grafico ---
#plt.title("Starch consumption over time")
plt.xlabel("Time (s)", fontweight='bold', fontsize=15)
#plt.ylabel("Valore")
plt.grid(True, linestyle="--", alpha=0.5)
plt.legend(prop={'weight': 'bold', 'size' : 15})
plt.tight_layout(pad=2.0)

plt.xticks(fontsize=15, fontweight='bold')
plt.yticks(fontsize=15, fontweight='bold')
ax = plt.gca()
ax.yaxis.set_major_formatter(formatter)
plt.show()
