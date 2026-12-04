import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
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
CSV_DIR_CONSUMO = "isto_data2/ris1far"
CSV_DIR_PRODUZIONE = "isto_data3/ris1far"

csv_files3 = [
    [["reward_s0.1_rs0.001.csv", "reward_s0.1_rs0.005.csv", "reward_s0.1_rs0.01.csv"],
     ["reward_s0.5_rs0.001.csv", "reward_s0.5_rs0.005.csv", "reward_s0.5_rs0.01.csv"],
     ["reward_s0.9_rs0.001.csv", "reward_s0.9_rs0.005.csv", "reward_s0.9_rs0.01.csv"]],
    
    [["source_s0.1_rs0.001.csv", "source_s0.1_rs0.005.csv", "source_s0.1_rs0.01.csv"],
     ["source_s0.5_rs0.001.csv", "source_s0.5_rs0.005.csv", "source_s0.5_rs0.01.csv"],
     ["source_s0.9_rs0.001.csv", "source_s0.9_rs0.005.csv", "source_s0.9_rs0.01.csv"]],
    
    [["central_s0_rs0.001.csv", "central_s0_rs0.005.csv", "central_s0_rs0.01.csv"]],
    
    [["up_s0.1_rs0.csv"],
     ["up_s0.5_rs0.csv"],
     ["up_s0.9_rs0.csv"]],
    
    [["pathmin_s0_rs0.csv"]]  # <-- GRUPPO 5
]

group_colors = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple"]
group_labels = ["Reward", "Source-Sink", "Equal Sharing", "No Redistribution", "PathMin"]

# ================================================================
# FUNZIONE: RAPPORTO TRA SOMMATORIE
# ================================================================
def calcola_ratio_sommatorie(file_consumo, file_produzione):
    """
    ratio = sum(prima colonna PRODUZIONE) / sum(prima colonna CONSUMO
    """
    df_cons = pd.read_csv(file_consumo)
    df_prod = pd.read_csv(file_produzione)

    sum_consumo = df_cons.iloc[:, 0].sum()
    sum_produzione = df_prod.iloc[:, 0].sum()

    return sum_produzione / sum_consumo if sum_consumo != 0 else np.nan

# ================================================================
# CALCOLO MEDIA E VARIANZA PER OGNI RIGA
# ================================================================
mean_values = []
variance_values = []
mean_labels = []

for group in csv_files3:
    for r_idx, row in enumerate(group):
        ratios = []
        for filename in row:
            consumo_path = os.path.join(CSV_DIR_CONSUMO, filename)
            produzione_path = os.path.join(CSV_DIR_PRODUZIONE, filename)
            if not os.path.exists(consumo_path) or not os.path.exists(produzione_path):
                raise FileNotFoundError(f"Manca uno dei due file: {filename}")
            ratios.append(calcola_ratio_sommatorie(consumo_path, produzione_path))

        ratios = np.array(ratios)
        mean_values.append(np.nanmean(ratios))
        variance_values.append(np.nanvar(ratios))
        mean_labels.append(f"U{r_idx + 1}" if len(row) > 1 else "U1")

# ================================================================
# PLOT ISTOGRAMMA (MEDIA + VARIANZA)
# ================================================================
fig, ax = create_standard_axes()
bar_width = 1.0
group_spacing = 2.0

# Calcolo posizioni X dinamiche
x = []
current_x = 0
group_sizes = [len(g) for g in csv_files3]

for size in group_sizes:
    x.extend([current_x + i * bar_width for i in range(size)])
    current_x = x[-1] + bar_width + group_spacing

x = np.array(x)

# Colori dinamici
colors = []
for i, size in enumerate(group_sizes):
    colors.extend([group_colors[i]]*size)

# Indice del valore massimo globale
max_idx = int(np.nanargmax(mean_values))

# Barre con evidenziazione del massimo
for i, (xi, mean_val, var_val, color) in enumerate(zip(x, mean_values, variance_values, colors)):
    edge_col = "red" if i == max_idx else "black"
    edge_w   = 2.5 if i == max_idx else 1.0

    ax.bar(
        xi,
        mean_val,
        width=bar_width,
        color=color,
        edgecolor=edge_col,
        linewidth=edge_w
    )

    ax.errorbar(
        xi,
        mean_val,
        yerr=np.sqrt(var_val),
        fmt='none',
        ecolor='black',
        capsize=5
    )

    if i == max_idx:
        ax.text(
            xi,
            mean_val + np.sqrt(var_val) * 1.04,
            f"{mean_val:.2f}",
            ha="center",
            va="bottom",
            fontsize=15,
            fontweight="bold"
        )

# Linee tra barre dello stesso gruppo
start = 0
for size in group_sizes:
    for xi in x[start:start + size - 1]:
        ax.axvline(x=xi + bar_width, color="lightgray", linewidth=1.0)
    start += size

# Asse X e legenda
ax.set_xticks(x)
ax.set_xticklabels(mean_labels, rotation=45, fontsize=15, fontweight="bold")
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in group_colors]
if CSV_DIR_CONSUMO == "isto_data2/equidistant":
    ax.legend(handles, group_labels, loc="lower right",
              prop={'weight': 'bold', 'size': 15})

ax.set_ylabel("Global Foraging Efficiency", fontsize=15, fontweight="bold")
ax.grid(axis="y", linestyle="--", alpha=0.4)
ax.set_ylim(bottom=0, top=max(mean_values) * 1.17)
plt.xticks(fontsize=15, fontweight="bold")
plt.yticks(fontsize=15, fontweight="bold")
plt.tight_layout(pad=2.0)
plt.show()