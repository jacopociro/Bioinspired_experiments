import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from math import acos, degrees
from matplotlib.gridspec import GridSpec

def create_standard_axes():
    fig = plt.figure(figsize=(10, 5))
    gs = GridSpec(
        1, 1,
        left=0.15,
        right=0.95,
        bottom=0.25,
        top=0.95
    )
    ax = fig.add_subplot(gs[0])
    return fig, ax
# === CONFIGURAZIONE ===
POS_CSV = "Equidistant/pathmin/pos_file0.csv"     
DIR_CSV = "Equidistant/pathmin/zaxis0.csv"    
OUTPUT_CSV = "alignment_output.csv"
ANGLE_THRESHOLD = 45  # gradi
RESOURCES = [(50, 0, 0), (-50, 0, 0)]  # Posizioni risorse come tuple (x, y, z)
TIME_STEP = 18  # secondi per step

# === FUNZIONE PER CALCOLARE L'ANGOLO TRA DUE VETTORI ===
def angle_between(v1, v2):
    dot = np.dot(v1, v2)
    norm_prod = np.linalg.norm(v1) * np.linalg.norm(v2)
    if norm_prod == 0:
        return 180
    cos_theta = dot / norm_prod
    cos_theta = np.clip(cos_theta, -1.0, 1.0)
    return degrees(acos(cos_theta))

# === LETTURA DATI ===
positions = pd.read_csv(POS_CSV)
directions = pd.read_csv(DIR_CSV)

if positions.shape[1] != directions.shape[1]:
    raise ValueError("Numero di colonne nei due CSV deve combaciare.")

num_roots = positions.shape[1] // 3
num_steps = len(positions)

# === CALCOLO PERCENTUALE DI TEMPO ON TARGET PER CIASCUNA RISORSA ===
percent_on_target = np.zeros((num_roots, len(RESOURCES)))

for r in range(num_roots):
    for i, res in enumerate(RESOURCES):
        hits = 0
        for t in range(num_steps):
            pos = positions.iloc[t, r*3:(r+1)*3].to_numpy()
            dir_vec = directions.iloc[t, r*3:(r+1)*3].to_numpy()
            res_vec = np.array(res) - pos
            angle = angle_between(dir_vec, res_vec)
            if angle < ANGLE_THRESHOLD:
                hits += 1
        percent_on_target[r, i] = hits / num_steps * 100

# === CALCOLO PERCENTUALE RESTANTE ===
percent_remaining = 100 - percent_on_target.sum(axis=1)

# === ISTOGRAMMA STACKED CON LABEL PERCENTUALI ===
radici = [f"Root Agent {r+1}" for r in range(num_roots)]
width = 0.6
x = np.arange(num_roots)

fig, ax = create_standard_axes()
bars3 = plt.bar(x, percent_remaining, width, label='Exploring')
bars1 = plt.bar(x, percent_on_target[:, 0], width, bottom=percent_remaining, label="Nitrogen", color="aqua")
bars2 = plt.bar(x, percent_on_target[:, 1], width, bottom= percent_remaining + percent_on_target[:, 0], label="Phosphorus", color='plum')


# MIN_DY = 10  # distanza minima verticale in percentuale

# for i in range(num_roots):

#     # calcolo y centrali delle tre sezioni
#     y1 = percent_remaining[i] / 2
#     y2 = percent_remaining[i] + percent_on_target[i, 0] / 2
#     y3 = percent_remaining[i] + percent_on_target[i, 0] + percent_on_target[i, 1] / 2

#     # controllo distanza label 1–2
#     if abs(y2 - y1) < MIN_DY:
#         y1 = y2 - MIN_DY

#     # controllo distanza label 2–3
#     if abs(y3 - y2) < MIN_DY:
#         y2 = y3 - MIN_DY
#         y3 = min(y3, 97)

#     # label Risorsa 1
#     plt.text(
#         x[i], y1,
#         f"{percent_remaining[i]:.1f}%",
#         ha='center', va='center',
#         fontsize=15, fontweight='bold'
#     )

#     # label Risorsa 2
#     plt.text(
#         x[i], y2,
#         f"{percent_on_target[i, 0]:.1f}%",
#         ha='center', va='center',
#         fontsize=15, fontweight='bold'
#     )

#     # label restante
#     plt.text(
#         x[i], y3,
#         f"{percent_on_target[i, 1]:.1f}%",
#         ha='center', va='center',
#         fontsize=15, fontweight='bold'
#     )


plt.xticks(x, radici)
plt.ylabel("Time Percentage (%)", fontweight='bold', fontsize=15)
plt.ylim(0, 100)
#plt.title(f"Time spent on target", fontweight='bold', fontsize=15)
if POS_CSV == "Equidistant/central/Rsplit 0.001/pos_file0.csv":  
    plt.legend(prop={'weight': 'bold', 'size' : 15}, loc = 'lower right')
plt.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout(pad=2.0)
    
#plt.xticks(fontsize=15, fontweight='bold')
plt.xticks([])
plt.yticks(fontsize=15, fontweight='bold')

# === TABELLA SOTTO IL GRAFICO ===

# preparo i dati (righe = categorie, colonne = root agents)
table_data = np.vstack([
    percent_remaining,
    percent_on_target[:, 0],
    percent_on_target[:, 1]
])

row_labels = ["Exploring", "Nitrogen", "Phosphorus"]
col_labels = radici

# formatto i numeri
cell_text = [[f"{val:.1f}%" for val in row] for row in table_data]

# creo la tabella
table = plt.table(
    cellText=cell_text,
    rowLabels=row_labels,
    colLabels=col_labels,
    loc='bottom',
    cellLoc='center'
)
# === COLORAZIONE PRIMA COLONNA (row labels) ===

colors = {
    1: 'tab:blue',      # Exploring (default barre)
    2: 'aqua',       # Nitrogen
    3: 'plum'        # Phosphorus
}

for (row, col), cell in table.get_celld().items():
    if col == -1 and row > 0:
        cell.set_facecolor(colors.get(row, 'white'))
    # header (nomi colonne)
    if row == 0:
        cell.set_text_props(fontsize=28, weight='bold')
    else:
        cell.set_text_props(fontsize=28, weight='bold')
    
    # linee più spesse
    cell.set_linewidth(1.5)
    cell.set_edgecolor('black')
# scaling per leggibilità
table.scale(1, 1.5)

# spazio extra per la tabella
plt.subplots_adjust(bottom=0.3)

plt.show()

# # === SALVATAGGIO CSV RISULTATI ===
# df_percent = pd.DataFrame(percent_on_target, columns=[f"Risorsa {i+1}" for i in range(len(RESOURCES))])
# df_percent["Restante"] = percent_remaining
# df_percent.index = radici
# df_percent.to_csv("alignment_percentages.csv")
# print("CSV delle percentuali salvato: alignment_percentages.csv")

# === DISTANZA TRA RADICI E RISORSE NEL TEMPO ===
distances_over_time = np.zeros((num_steps, num_roots, len(RESOURCES)))

for t in range(num_steps):
    for r in range(num_roots):
        pos = positions.iloc[t, r*3:(r+1)*3].to_numpy()
        for i, res in enumerate(RESOURCES):
            res_vec = np.array(res)
            distances_over_time[t, r, i] = np.linalg.norm(res_vec - pos)

# === PLOT DISTANZE NEL TEMPO ===
time_axis = np.arange(0, num_steps * TIME_STEP, TIME_STEP)

for i, res in enumerate(RESOURCES):
    fig, ax = create_standard_axes()
    for r in range(num_roots):
        plt.plot(time_axis, distances_over_time[:, r, i], label=f"Root Agent {r+1}")
    
    plt.xlabel("Time (s)", fontweight='bold', fontsize=15)
    plt.ylabel("Distance (cm)", fontweight='bold', fontsize=15)
    if i == 0:
        plt.title(f"Root distance from Nitrogen in time")
    else:
        plt.title(f"Root distance from Phosphorus in time")
    #plt.legend(prop={'weight': 'bold', 'size' : 15})
    plt.grid(True, linestyle='--', alpha=0.4)
    plt.tight_layout(pad=2.0)
    
    plt.xticks(fontsize=15, fontweight='bold')
    plt.yticks(fontsize=15, fontweight='bold')

    plt.show()
