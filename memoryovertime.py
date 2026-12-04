import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from matplotlib.ticker import ScalarFormatter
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

# Formatter scientifico
formatter = ScalarFormatter(useMathText=False)
formatter.set_scientific(True)
formatter.set_powerlimits((0, 0))

# ================================================================
# CONFIGURAZIONE
# ================================================================
CSV_PATH = "Equidistant/central/Rsplit 0.001/root_mem_file0.csv"
CSV_PATH1 = "Equidistant/central/Rsplit 0.001//p_file0.csv"
TIME_STEP = 18  # secondi

# Lettura CSV
df = pd.read_csv(CSV_PATH).select_dtypes(include=[float, int])
df1 = pd.read_csv(CSV_PATH1).select_dtypes(include=[float, int])
num_points = min(len(df), len(df1))
time = np.arange(0, num_points * TIME_STEP, TIME_STEP)

# ================================================================
# CONFIGURAZIONE COLORI E STILI
# ================================================================
colors_odd  = ['aqua'] * 5
colors_even = ['magenta'] * 5
linestyles_odd  = ['-', '--', '-.', ':', (0, (5, 1))]
linestyles_even = ['-', '--', '-.', ':', (0, (3, 5, 1, 5))]
linewidths_odd  = [2, 2, 2.5, 2.5, 3]
linewidths_even = [2, 2, 2.5, 2.5, 3]

# ================================================================
# PLOT COLONNE DISPARI
# ================================================================
fig1, ax1 = create_standard_axes()
for i in range(5):
    col = df.iloc[:, 2*i]   # colonne 0,2,4,6,8
    ax1.plot(time, col[:num_points],
             color=colors_odd[i],
             linestyle=linestyles_odd[i],
             linewidth=linewidths_odd[i],
             label=f'Root Agent{i+1} Nitrogen')

ax1.set_xlabel("Time (s)", fontsize=15, fontweight='bold')
ax1.set_ylabel("Stored Amount $[\\frac{\\mu molN}{cm^{3}}]$", fontsize=15, fontweight='bold')
ax1.grid(True, linestyle="--", alpha=0.5)
if CSV_PATH == "Equidistant/central/Rsplit 0.001/root_mem_file0.csv":
    ax1.legend(prop={'weight':'bold','size':15}, loc='lower right')
ax1.yaxis.set_major_formatter(formatter)
plt.xticks(fontsize=15, fontweight='bold')
plt.yticks(fontsize=15, fontweight='bold')
plt.tight_layout()
plt.show()

# ================================================================
# PLOT COLONNE PARI
# ================================================================
fig2, ax2 = create_standard_axes()
for i in range(5):
    col = df.iloc[:, 2*i+1]  # colonne 1,3,5,7,9
    ax2.plot(time, col[:num_points],
             color=colors_even[i],
             linestyle=linestyles_even[i],
             linewidth=linewidths_even[i],
             label=f'Root Agent{i+1} Phosphorus')

ax2.set_xlabel("Time (s)", fontsize=15, fontweight='bold')
ax2.set_ylabel("Stored Amount $[\\frac{\\mu molP}{cm^{3}}]$", fontsize=15, fontweight='bold')
ax2.grid(True, linestyle="--", alpha=0.5)
if CSV_PATH == "Equidistant/central/Rsplit 0.001/root_mem_file0.csv":
    ax2.legend(prop={'weight':'bold','size':15}, loc='lower right')
ax2.yaxis.set_major_formatter(formatter)
plt.xticks(fontsize=15, fontweight='bold')
plt.yticks(fontsize=15, fontweight='bold')
plt.tight_layout()
plt.show()
