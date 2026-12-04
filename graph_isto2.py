import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
from matplotlib.ticker import ScalarFormatter
from matplotlib.gridspec import GridSpec

# === FORMATTER ===
formatter = ScalarFormatter(useMathText=False)
formatter.set_scientific(True)
formatter.set_powerlimits((0, 0)) 

# === FIGURA ===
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

# === CONFIG ===
CSV_DIR = "isto_data2/ris1far"

YLABEL = "Starch cost $[\\frac{\\mu molC_{8}}{gFW}]$"

# === STRUTTURA GRUPPI ===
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
        ["up_s0.1_rs0.csv"], 
        ["up_s0.5_rs0.csv"],
        ["up_s0.9_rs0.csv"]
    ],
    [  # Gruppo 5
        ["pathmin_s0_rs0.csv"]
    ]
]

component_labels = ['Maintenance cost', 'Growth cost', 'Uptake cost']
component_colors = ["sandybrown", "saddlebrown", "peru"]

group_labels = [
    "Reward",
    "Source–Sink",
    "Equal Sharing",
    "No Redistribution",
    "PathMin"
]

bar_width = 1.0
group_spacing = 2.0

# === LETTURA DATI ===
def read_csv_columns(csv_file):
    path = os.path.join(CSV_DIR, csv_file)
    df = pd.read_csv(path)
    numeric_df = df.select_dtypes(include=[float, int])

    if numeric_df.shape[1] < 4:
        raise ValueError(f"{csv_file} deve avere almeno 4 colonne numeriche")

    col2_sum = numeric_df.iloc[:, 1].sum()
    col3_sum = numeric_df.iloc[:, 2].sum()
    col4_sum = numeric_df.iloc[:, 3].sum()

    return np.array([col4_sum, col3_sum, col2_sum])


# === CALCOLO MEDIE E VARIANZE ===
group_vals = []
group_vars = []

for group in csv_files:
    vals = []
    vars_ = []

    for row in group:
        row_data = np.array([read_csv_columns(f) for f in row])
        vals.append(row_data.mean(axis=0))
        vars_.append(row_data.var(axis=0))

    group_vals.append(vals)
    group_vars.append(vars_)


# === PREPARAZIONE PLOT ===
fig, ax = create_standard_axes()

x_positions = []
current_x = 0
all_vals = []
all_vars = []

for vals, vars_ in zip(group_vals, group_vars):
    x_group = np.arange(len(vals)) * bar_width + current_x
    x_positions.append(x_group)

    all_vals.extend(vals)
    all_vars.extend(vars_)

    # nessuno spazio extra per PathMin
    current_x = x_group[-1] + bar_width + group_spacing

all_vals = np.array(all_vals)
all_vars = np.array(all_vars)

# === STACK MINIMO ===
total_vals = all_vals.sum(axis=1)
min_idx = np.argmin(total_vals)
min_value = total_vals[min_idx]

# === PLOT BARRE STACKED ===
for idx, (xi, v, var) in enumerate(zip(np.concatenate(x_positions), all_vals, all_vars)):
    bottom = 0
    is_min = (idx == min_idx)

    for vi, var_i, color in zip(v, var, component_colors):
        ax.bar(
            xi,
            vi,
            width=bar_width,
            bottom=bottom,
            color=color,
            edgecolor="red" if is_min else "black",
            linewidth=2.0 if is_min else 1.0
        )

        ax.errorbar(
            xi,
            bottom + vi,
            yerr=np.sqrt(var_i),
            fmt='none',
            ecolor='black',
            capsize=5
        )

        bottom += vi

    # label minimo
    if is_min:
        ax.text(
            xi,
            bottom * 1.001,
            f"{min_value:.4f}",
            ha="center",
            va="bottom",
            fontsize=15,
            fontweight="bold"
        )

# === LABEL GRUPPI ===
group_centers = [np.mean(xg) for xg in x_positions]
max_top = max(total_vals)

for i, (label, xc) in enumerate(zip(group_labels, group_centers)):
    pos = max_top * (1.02 if i not in [1, 3] else 1.012)
    ax.text(
        xc,
        pos,
        label,
        ha="center",
        va="bottom",
        fontsize=15,
        fontweight="bold"
    )

# === ASSE X ===
xticklabels = []
for group in csv_files:
    for r_idx in range(len(group)):
        xticklabels.append(f"U{r_idx+1}")

ax.set_xticks(np.concatenate(x_positions))
ax.set_xticklabels(xticklabels, rotation=45, fontsize=15, fontweight='bold')

# === LEGENDA ===
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in component_colors]
if CSV_DIR == 'isto_data2/equidistant':
    ax.legend(handles, component_labels,
              loc='lower right',
              prop={'weight': 'bold', 'size': 15})

# === STILE ===
ax.grid(axis="y", linestyle="--", alpha=0.4)
ax.set_ylabel(YLABEL, fontsize=15, fontweight='bold')
ax.set_ylim(bottom=0.07, top=max_top * 1.03)
ax.yaxis.set_major_formatter(formatter)

plt.tight_layout(pad=2.0)
plt.xticks(fontsize=15, fontweight='bold')
plt.yticks(fontsize=15, fontweight='bold')

plt.show()