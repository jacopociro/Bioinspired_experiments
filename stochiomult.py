"""
Script: plot_ratio_groups_over_time.py
Descrizione:
    Legge file CSV organizzati in 4 gruppi:
      - Gruppo 1: file con 10 colonne
      - Gruppo 2: file con 2 colonne
      - Gruppo 3: file con 2 colonne
      - Gruppo 4: file con 2 colonne

    Per ogni riga:
      - Gruppo 1: somma colonne pari e colonne dispari del file, somma con il file corrispondente del secondo set
      - Gruppo 2: somma colonne con il file del secondo set come da logica pari/dispari
      - Gruppi 3 e 4: ratio standard col1/col2
    Un punto ogni 18 secondi.

Autore: [il tuo nome]
Data: 2025-11-14
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ================================================================
# CONFIGURAZIONE
# ================================================================
CSV_DIR = "stochi_data/ris1far"
CSV_DIR1 = "stochi_data1/ris1far"
TIME_STEP = 18
# ================================================================

# === FILES ===
csv_files = [
    [  # Gruppo 1
        ["reward_s0.1_rs0.001.csv", "reward_s0.1_rs0.005.csv", "reward_s0.1_rs0.01.csv"],
        ["reward_s0.5_rs0.001.csv", "reward_s0.5_rs0.005.csv", "reward_s0.5_rs0.01.csv"],
        ["reward_s0.9_rs0.001.csv", "reward_s0.9_rs0.005.csv", "reward_s0.9_rs0.01.csv"],
    ],
    [  # Gruppo 2
        ["source_s0.1_rs0.001.csv", "source_s0.1_rs0.005.csv", "source_s0.1_rs0.01.csv"],
        ["source_s0.5_rs0.001.csv", "source_s0.5_rs0.005.csv", "source_s0.5_rs0.01.csv"],
        ["source_s0.9_rs0.001.csv", "source_s0.9_rs0.005.csv", "source_s0.9_rs0.01.csv"],
    ],
    [  # Gruppo 3
        ["central_s0_rs0.001.csv", "central_s0_rs0.005.csv", "central_s0_rs0.01.csv"]
    ],
    [  # Gruppo 4
        ["up_s0.1_rs0.csv", "up_s0.5_rs0.csv", "up_s0.9_rs0.csv"]
    ],
]

csv_files1 = [
    [  # Gruppo 1
        ["reward_s0.1_rs0.001.csv", "reward_s0.1_rs0.005.csv", "reward_s0.1_rs0.01.csv"],
        ["reward_s0.5_rs0.001.csv", "reward_s0.5_rs0.005.csv", "reward_s0.5_rs0.01.csv"],
        ["reward_s0.9_rs0.001.csv", "reward_s0.9_rs0.005.csv", "reward_s0.9_rs0.01.csv"],
    ],
    [  # Gruppo 2
        ["source_s0.1_rs0.001.csv", "source_s0.1_rs0.005.csv", "source_s0.1_rs0.01.csv"],
        ["source_s0.5_rs0.001.csv", "source_s0.5_rs0.005.csv", "source_s0.5_rs0.01.csv"],
        ["source_s0.9_rs0.001.csv", "source_s0.9_rs0.005.csv", "source_s0.9_rs0.01.csv"],
    ],
    [  # Gruppo 3
        ["central_s0_rs0.001.csv", "central_s0_rs0.005.csv", "central_s0_rs0.01.csv"]
    ],
    [  # Gruppo 4
        ["up_s0.1_rs0.csv", "up_s0.5_rs0.csv", "up_s0.9_rs0.csv"]
    ],
]
group_titles = [
    "Reward",
    "Source-Sink",
    "Equal Sharing",
    "No Redistribution"
]

# ================================================================
# FUNZIONI DI CALCOLO
# ================================================================
def compute_ratio_group1(file_a_path, file_b_path):
    df_a = pd.read_csv(file_a_path)
    df_b = pd.read_csv(file_b_path)
    num_a = df_a.select_dtypes(include=[float, int])
    num_b = df_b.select_dtypes(include=[float, int])
    
    sum_even = num_a.iloc[:, ::2].sum(axis=1)  # colonne pari del primo file
    sum_odd  = num_a.iloc[:, 1::2].sum(axis=1)   # colonne dispari del primo file
    
    col1 = sum_even + num_b.iloc[:, 0]  # somma con colonna 1 del secondo file
    col2 = sum_odd + num_b.iloc[:, 1]   # somma con colonna 2 del secondo file
    # col1 = num_b.iloc[:, 0]  # somma con colonna 1 del secondo file
    # col2 = num_b.iloc[:, 1] 
    # col1 = sum_even  # somma con colonna 1 del secondo file
    # col2 = sum_odd  
    ratio = np.where(col2 != 0, col1 / col2, np.nan)
    time = np.arange(0, len(ratio) * TIME_STEP, TIME_STEP)
    return time, ratio

def compute_ratio_standard(file_path):
    df = pd.read_csv(file_path)
    num = df.select_dtypes(include=[float, int])
    col1 = num.iloc[:, 0]
    col2 = num.iloc[:, 1]
    ratio = np.where(col2 != 0, col1 / col2, np.nan)
    time = np.arange(0, len(ratio) * TIME_STEP, TIME_STEP)
    return time, ratio

# ================================================================
# PLOT
# ================================================================
for group_idx in range(4):
    group_a = csv_files[group_idx]
    group_b = csv_files1[group_idx]
    
    fig, ax = plt.subplots(figsize=(10,5))
    #ax.set_title(group_titles[group_idx])
    ax.set_xlabel("Time (s)", fontsize=15, fontweight='bold')
    ax.set_ylabel("Ratio (Nitrogen/Phosphorus)", fontsize=15, fontweight='bold')
    
    color_map = plt.cm.get_cmap("copper", sum(len(row) for row in group_a))
    color_idx = 0
    
    for r in range(len(group_a)):
        for c in range(len(group_a[r])):
            file_a = os.path.join(CSV_DIR, group_a[r][c])
            

            # applica la logica di somma pari/dispari + colonna del secondo file
            file_b = os.path.join(CSV_DIR1, group_b[r][c])
            time, ratio = compute_ratio_group1(file_a, file_b)
            if group_idx == 3:
                r = -1
            if group_idx == 2:
                c = -1
            ax.plot(time, ratio, linewidth=1.8, label=f"U{r+1}Q{c+1}", color=color_map(color_idx))
            color_idx += 1
            
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(fontsize=7, loc="best",prop={'weight': 'bold', 'size' : 15})
    fig.tight_layout(pad=2.0)
    plt.xticks(fontsize=15, fontweight='bold')
    plt.yticks(fontsize=15, fontweight='bold')
    plt.show()
