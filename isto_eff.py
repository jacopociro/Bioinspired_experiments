import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ================================================================
# CONFIGURAZIONE
# ================================================================
CSV_DIR_CONSUMO = "isto_data2/equidistant"
CSV_DIR_PRODUZIONE = "isto_data3/equidistant"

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
     ["up_s0.9_rs0.csv"]]
]

group_colors = ["tab:blue", "tab:orange", "tab:green", "tab:red"]
group_labels = ["Reward", "Source-Sink", "Equal Sharing", "No Redistribution"]

# ================================================================
# FUNZIONI
# ================================================================
def calcola_efficienza(file_consumo, file_produzione):
    """
    Calcola la media dell'efficienza Eout / Ein sul numero di campioni presenti nei CSV.
    """
    df_out = pd.read_csv(file_consumo)
    df_in = pd.read_csv(file_produzione)
    
    # Efficienza riga per riga
    eff_per_riga = df_out.iloc[:, 0] / df_in.iloc[:,0].sum()
    
    # Media sull'intervallo
    media_eff = eff_per_riga.mean()
    
    
    return media_eff

def efficienza_temporale(file_consumo, file_produzione):
    """Ritorna Eout cumulativo / somma totale Ein per ogni riga di consumo"""
    df_out = pd.read_csv(file_consumo)
    df_in = pd.read_csv(file_produzione)
    Ein_tot = df_in.iloc[:,0].sum()  # somma totale produzione
    eff = df_out.iloc[:,0] / Ein_tot
    return eff.values



# ================================================================
# CALCOLO MEDIE E VARIANZE PER RIGA
# ================================================================
mean_values = []
variance_values = []
mean_labels = []

for g_idx, group in enumerate(csv_files3):
    for r_idx, row in enumerate(group):
        efficienze_riga = []
        for filename in row:
            consumo_path = os.path.join(CSV_DIR_CONSUMO, filename)
            produzione_path = os.path.join(CSV_DIR_PRODUZIONE, filename)
            if not os.path.exists(consumo_path) or not os.path.exists(produzione_path):
                raise FileNotFoundError(f"Manca uno dei due file: {filename}")
            eff = calcola_efficienza(produzione_path, consumo_path)
            efficienze_riga.append(eff)
        
        efficienze_riga = np.array(efficienze_riga)
        mean_values.append(efficienze_riga.mean())
        variance_values.append(efficienze_riga.var())
        
        label_idx = r_idx + 1 if len(group) > 1 else 0
        mean_labels.append(f"U{label_idx}")

# ================================================================
# PLOT MEDIE E VARIANZE
# ================================================================
fig, ax = plt.subplots(figsize=(10,5))
bar_width = 1.0
group_spacing = 2.0

n1, n2, n3, n4 = 3,3,1,3
x = []

current_x = 0
x.extend([current_x + i*bar_width for i in range(n1)])
current_x = x[-1] + bar_width + group_spacing
x.extend([current_x + i*bar_width for i in range(n2)])
current_x = x[-1] + bar_width + group_spacing
x.append(current_x)
current_x = x[-1] + bar_width + group_spacing
x.extend([current_x + i*bar_width for i in range(n4)])
x = np.array(x)

colors = ["tab:blue"]*n1 + ["tab:orange"]*n2 + ["tab:green"]*n3 + ["tab:red"]*n4

for xi, mean_val, var_val, color in zip(x, mean_values, variance_values, colors):
    ax.bar(xi, mean_val, width=bar_width, color=color, edgecolor="black")
    ax.errorbar(xi, mean_val, yerr=np.sqrt(var_val), fmt='none', ecolor='black', capsize=5)

group_sizes = [n1,n2,n3,n4]
start = 0
for size in group_sizes:
    for xi in x[start:start+size-1]:
        ax.axvline(x=xi + bar_width, color="lightgray", linewidth=1.0, zorder=2)
    start += size

group_centers = []
start = 0
for size in group_sizes:
    group_centers.append(np.mean(x[start:start+size]))
    start += size

# for label, xc in zip(group_labels, group_centers):
#     ax.text(xc, max(mean_values)*1.05, label, ha="center", va="bottom", fontsize=15, fontweight='bold')

ax.set_xticks(x)
ax.set_xticklabels(mean_labels, rotation=45, fontsize=15, fontweight='bold')
handles = [plt.Rectangle((0,0),1,1,color=c) for c in group_colors]
ax.legend(handles, group_labels, loc="lower left", prop={'weight':'bold','size':15})
ax.set_ylabel("Effiency (Ein / Eout)", fontsize=15, fontweight='bold')
ax.grid(axis="y", linestyle="--", alpha=0.4)

plt.xticks(fontsize=15, fontweight='bold')
plt.yticks(fontsize=15, fontweight='bold')
plt.tight_layout(pad=2.0)
plt.show()

# ================================================================
# PLOT EFFICIENZA NEL TEMPO (in secondi)
# ================================================================
# Scegliamo ad esempio il primo CSV del primo gruppo
file_consumo = os.path.join(CSV_DIR_CONSUMO, csv_files3[0][0][0])
file_produzione = os.path.join(CSV_DIR_PRODUZIONE, csv_files3[0][0][0])


eff_time = efficienza_temporale(file_produzione, file_consumo)

# Converte time step in secondi
time_sec = np.arange(len(eff_time)) * 18  # 18 secondi per step

plt.figure(figsize=(10,5))
plt.plot(time_sec, eff_time, linestyle='-', color='tab:blue', label="Efficienza nel tempo")
plt.xlabel("Time (s)", fontsize=15, fontweight='bold')
plt.ylabel("Efficiency (Ein / Eout)", fontsize=15, fontweight='bold')
plt.grid(linestyle='--', alpha=0.4)
plt.xticks(fontsize=15, fontweight='bold')
plt.yticks(fontsize=15, fontweight='bold')
plt.tight_layout(pad=2.0)
plt.show()


