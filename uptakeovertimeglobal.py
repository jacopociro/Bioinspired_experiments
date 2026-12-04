"""
Script: plot_even_odd_sum_over_time.py
Descrizione:
    Legge un file CSV con 10 colonne numeriche (prima riga = stringhe)
    e plottare nel tempo (1 secondo per step) due curve:
        • Curva 1 = sommatoria delle colonne dispari (1, 3, 5, 7, 9)
        • Curva 2 = sommatoria delle colonne pari (2, 4, 6, 8, 10)

Autore: [il tuo nome]
Data: 2025-11-13
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ================================================================
# CONFIGURAZIONE - MODIFICA QUI
# ================================================================
CSV_PATH = "Ris2far/bio/reward/split 0.1/Rsplit 0.01/uptake_file0.csv"  # <--- INSERISCI QUI IL PERCORSO DEL TUO FILE CSV
TIME_STEP = 18  # secondi tra un campione e l'altro
# ================================================================

# --- Caricamento file ---
if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"File non trovato: {CSV_PATH}")

# Legge il CSV ignorando la prima riga (nomi o stringhe)
df = pd.read_csv(CSV_PATH, skiprows=1)

# Mantiene solo le colonne numeriche
numeric_df = df.select_dtypes(include=[float, int])
if numeric_df.shape[1] < 10:
    raise ValueError(f"Il file deve contenere almeno 10 colonne numeriche, trovate {numeric_df.shape[1]}")

# --- Calcolo delle somme ---
even_sum = numeric_df.iloc[:, 1::2].sum(axis=1)  # colonne pari (index 1,3,5,7,9)
odd_sum  = numeric_df.iloc[:, 0::2].sum(axis=1)  # colonne dispari (index 0,2,4,6,8)

# --- Creazione asse temporale ---
num_points = len(numeric_df)
time = np.arange(0, num_points * TIME_STEP, TIME_STEP)

# --- Plot ---
plt.figure(figsize=(15, 6))
plt.plot(time, odd_sum, label="Nitrogen", color="aqua", linewidth=2) # controlla quale è nitrogeno e quale fosforo
plt.plot(time, even_sum, label="Phosphorus", color="magenta", linewidth=2)

# --- Personalizzazione grafico ---
#plt.title("Total Resources uptake over time")
plt.xlabel("Time (s)", fontsize=15, fontweight='bold')
#plt.ylabel("Somma dei valori")
plt.grid(True, linestyle="--", alpha=0.5)
plt.legend(prop={'weight': 'bold', 'size' : 15})
plt.tight_layout(pad=2.0)
plt.xticks(fontsize=15, fontweight='bold')
plt.yticks(fontsize=15, fontweight='bold')
plt.show()
