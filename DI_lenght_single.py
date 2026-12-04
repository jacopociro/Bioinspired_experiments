import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# === CONFIGURAZIONE ===
base_path = "pos_data/equidistant"  # <-- percorso CSV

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

case_study = ["Reward", "Source-Sink", "Equal Sharing", "No redistribution"]
TIME_STEP = 18  # secondi

# ================================================================
# FUNZIONE DISPERSION INDEX
# ================================================================
def calculate_dispersion_matrix(df):
    """
    Calcola la matrice dispersion index:
    shape = (num_time_steps, num_roots)
    """
    num_roots = df.shape[1] // 3
    num_steps = df.shape[0]

    xs = df.iloc[:, 0::3].to_numpy()
    ys = df.iloc[:, 1::3].to_numpy()
    zs = df.iloc[:, 2::3].to_numpy()

    disp_matrix = np.zeros((num_steps, num_roots))

    for t in range(num_steps):
        center = np.array([
            xs[t].mean(),
            ys[t].mean(),
            zs[t].mean()
        ])
        for r in range(num_roots):
            pos = np.array([xs[t, r], ys[t, r], zs[t, r]])
            disp_matrix[t, r] = np.linalg.norm(pos - center)

    return disp_matrix

# ================================================================
# PLOT: PRIMO FILE DI OGNI GRUPPO
# ================================================================
for idx, group in enumerate(csv_files):

    # --- PRIMO FILE DEL GRUPPO ---
    first_file = group[0][0]
    filepath = os.path.join(base_path, first_file)

    if not os.path.exists(filepath):
        print(f"File non trovato: {filepath}")
        continue

    df = pd.read_csv(filepath, skiprows=1)
    disp_matrix = calculate_dispersion_matrix(df)

    num_steps, num_roots = disp_matrix.shape
    time_axis = np.arange(num_steps) * TIME_STEP

    # --- PLOT ---
    fig, ax = plt.subplots(figsize=(10, 5))

    for r in range(num_roots):
        ax.plot(
            time_axis,
            disp_matrix[:, r],
            linewidth=2,
            label=f"Root {r+1}"
        )

    #ax.set_title(case_study[idx], fontsize=15, fontweight='bold')
    ax.set_xlabel("Time (s)", fontsize=15, fontweight='bold')
    ax.set_ylabel("Dispersion index", fontsize=15, fontweight='bold')

    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(prop={'weight': 'bold', 'size': 15})

    plt.xticks(fontsize=15, fontweight='bold')
    plt.yticks(fontsize=15, fontweight='bold')
    plt.tight_layout(pad=2.0)
    plt.show()


