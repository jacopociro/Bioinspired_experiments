import os
import numpy as np
import pandas as pd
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
# === CONFIGURAZIONE ===
base_path = "pos_data/equidistant"  # <-- Sostituisci con il percorso dei CSV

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

case_study = ["Reward","Source-Sink", "Equal Sharing", "No redistribution"]

# === FUNZIONI UTILI ===
def calculate_total_length(df):
    """Calcola la lunghezza totale di tutte le radici nel file"""
    num_roots = df.shape[1] // 3
    lengths = np.zeros(num_roots)
    
    for r in range(num_roots):
        x = df.iloc[:, r*3 + 0]
        y = df.iloc[:, r*3 + 1]
        z = df.iloc[:, r*3 + 2]
        # Somma delle distanze tra punti consecutivi
        total_length = np.sum(np.sqrt(np.diff(x)**2 + np.diff(y)**2 + np.diff(z)**2))
        lengths[r] = total_length
    
    return lengths.sum()  # Il totale è la somma delle lunghezze delle radici

def calculate_dispersion_matrix(df):
    """Calcola la matrice di dispersion index: shape (num_time_steps, num_roots)"""
    num_roots = df.shape[1] // 3
    num_steps = df.shape[0]
    disp_matrix = np.zeros((num_steps, num_roots))
    
    # Estrarre coordinate per tutte le radici
    xs = df.iloc[:, 0::3].to_numpy()  # colonne x
    ys = df.iloc[:, 1::3].to_numpy()  # colonne y
    zs = df.iloc[:, 2::3].to_numpy()  # colonne z
    
    for t in range(num_steps):
        # Baricentro al tempo t
        center = np.array([xs[t].mean(), ys[t].mean(), zs[t].mean()])
        for r in range(num_roots):
            root_pos = np.array([xs[t, r], ys[t, r], zs[t, r]])
            disp_matrix[t, r] = np.linalg.norm(root_pos - center)
    
    return disp_matrix

# === CALCOLO PER GRUPPI ===
group_results = []
dispersion_by_group = []
group_leghts_tot = []
for i, group in enumerate(csv_files):
    group_lengths = []
    group_disp_matrices = []  # accumula matrici dispersion index per gruppo
    
    for sublist in group:
        for file in sublist:
            filepath = os.path.join(base_path, file)
            try:
                df = pd.read_csv(filepath, skiprows=1)  # Ignora la prima riga
                total_length = calculate_total_length(df)
                disp_matrix = calculate_dispersion_matrix(df)
                
                group_lengths.append(total_length)
                group_leghts_tot.append(total_length)
                group_disp_matrices.append(disp_matrix)
            except Exception as e:
                print(f"Errore con il file {file}: {e}")
    
    # Dati lunghezze
    group_lengths = np.array(group_lengths)
    group_mean = np.mean(group_lengths)
    group_var = np.var(group_lengths, ddof=1)
    group_results.append((group_mean, group_var))
    
    # Dati dispersion index
    dispersion_by_group.append(np.stack(group_disp_matrices))  # shape: (num_files, num_steps, num_roots)
group_leghts_tot = np.array(group_leghts_tot)
mean_of_means = np.mean(group_leghts_tot)
var_of_means = np.var(group_leghts_tot)
# === OUTPUT CALCOLO MEDIE E VARIANZA ===
for idx, (mean, var) in enumerate(group_results, start=1):
    print(f"Gruppo {idx}:")
    print(f"  - Media Lunghezza Totale Finale = {mean:.4f}")
    print(f"  - Varianza = {var:.4f}")
    print("-" * 30)
    
# === CALCOLO MEDIA E VARIANZA DELLE MEDIE TRA I GRUPPI ===


print("\n=== Statistiche tra i gruppi ===")
print(f"Media delle medie = {mean_of_means:.4f}")
print(f"Varianza tra le medie = {var_of_means:.4f}")
print("-" * 30)

# === SALVA RISULTATI IN CSV ===
output_file = os.path.join(base_path, "group_length_stats.csv")

# Preparare i dati in tabella
data = {
    "Group": [f"Gruppo {i+1}" for i in range(len(group_results))] + ["Media tra Gruppi"],
    "Media Lunghezza Totale": [res[0] for res in group_results] + [mean_of_means],
    "Varianza Lunghezza Totale": [res[1] for res in group_results] + [var_of_means],
}

stats_df = pd.DataFrame(data)


# Salvare il CSV (sovrascrivendo se esiste)
stats_df.to_csv(output_file, index=False)
print(f"\nRisultati salvati in: {output_file}")

# === PLOT DISPERSION INDEX ===
# === PLOT DISPERSION INDEX ===
for idx, disp_stack in enumerate(dispersion_by_group, start=1):
    fig, ax = create_standard_axes()
    
    disp_mean = disp_stack.mean(axis=0)  # media sulle simulazioni
    disp_std = disp_stack.std(axis=0)    # deviazione standard
    
    num_roots = disp_mean.shape[1]
    num_steps = disp_mean.shape[0]

    # --- Asse temporale in secondi ---
    time_axis = np.arange(num_steps) * 18  # ogni step = 18 secondi

    for r in range(num_roots):
        ax.plot(time_axis, disp_mean[:, r], label=f"Root {r+1}")
        ax.fill_between(time_axis,
                        disp_mean[:, r] - disp_std[:, r],
                        disp_mean[:, r] + disp_std[:, r],
                        alpha=0.2)

    ax.set_title(f"Dispersion Index - {case_study[idx-1]}")
    ax.set_xlabel("Time (s)", fontweight='bold', fontsize=15)  # <-- cambiato
    ax.set_ylabel("Dispersion index (mean ± variance)", fontweight='bold', fontsize=15)
    if base_path == "pos_data/equidistant":
        ax.legend(prop={'weight': 'bold', 'size' : 15}, loc="lower right")
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout(pad=2.0)
    
    plt.xticks(fontsize=15, fontweight='bold')
    plt.yticks(fontsize=15, fontweight='bold')


    plt.show()

