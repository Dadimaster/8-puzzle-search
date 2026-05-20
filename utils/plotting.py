import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

size=(17,11)
def plot_costs(stima_finale, n_depth):
    fig, axes = plt.subplots(1, 3, figsize=(24, 7))

    # Grafico 1: costo di tutti gli algoritmi
    ax = axes[0]
    for record in stima_finale.values():
        x = list(range(1, len(record["costo"]) + 1))
        y = record["costo"]
        ax.plot(x, y, marker="o", label=record["nome"])

    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xlabel("numero problema")
    ax.set_ylabel("Costo (profondità soluzione)")
    ax.set_title("Costo algoritmi - tutti\ndepth: " + str(n_depth))
    ax.grid(True)

    # Grafico 2: costo di tutti gli algoritmi senza DFS
    ax = axes[1]
    for record in stima_finale.values():
        if record["nome"] == "DFS":
            continue
        x = list(range(1, len(record["costo"]) + 1))
        y = record["costo"]
        ax.plot(x, y, marker="o", label=record["nome"])

    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xlabel("numero problema")
    ax.set_ylabel("Costo (profondità soluzione)")
    ax.set_title("Costo algoritmi - senza DFS\ndepth: " + str(n_depth))
    ax.grid(True)

    # Grafico 3: n_child di tutti gli algoritmi
    ax = axes[2]
    for record in stima_finale.values():
        x = list(range(1, len(record["n_child"]) + 1))
        y = record["n_child"]
        ax.plot(x, y, marker="o", label=record["nome"])

    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xlabel("numero problema")
    ax.set_ylabel("n_child")
    ax.set_title("Generazione child\ndepth: " + str(n_depth))
    ax.grid(True)

    # Legenda unica sotto i tre grafici
    handles, labels = axes[0].get_legend_handles_labels()

    fig.legend(
        handles,
        labels,
        loc="lower center",
        ncol=5,
        bbox_to_anchor=(0.5, 0.02),
        frameon=True
    )

    # Lascia spazio in basso per la legenda
    plt.tight_layout(rect=[0, 0.10, 1, 1])

    plt.show()


def plot_media(media, depth):
    # Grafico 1: media n_expand con deviazione standard
    plt.figure(figsize=size)
    for record in media.values():
        x = depth
        y = record["media_n_expand"]
        plt.plot(x, y, marker="o", label=record["nome"])
    plt.xlabel("Profondità")
    plt.ylabel("Media n_expand")
    plt.title("Media nodi espansi in funzione della profondità")
    plt.yscale("log")
    plt.legend(loc="upper left", bbox_to_anchor=(1.02, 1))
    plt.tight_layout()
    plt.grid(True)
    plt.show()

    # Tabella 1: media n_expand +/- std_n_expand
    fig, ax = plt.subplots(figsize=size)
    ax.axis("off")
    row_labels = list(media.keys())
    col_labels = [str(d) for d in depth]
    cell_text = []
    for record in media.values():
        row = []
        for m, s in zip(record["media_n_expand"], record["std_n_expand"]):
            row.append(f"{int(round(m))} +/- {int(round(s))}")
        cell_text.append(row)
    table = ax.table(cellText=cell_text, rowLabels=row_labels, colLabels=col_labels, loc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1.2, 1.5)
    plt.title("Tabella media n_expand +/- std_n_expand")
    plt.tight_layout()
    plt.show()

    # Grafico 2: media n_memory
    plt.figure(figsize=size)
    for record in media.values():
        x = depth
        y = record["media_n_memory"]
        plt.plot(x, y, marker="o", label=record["nome"])
    plt.xlabel("Profondità")
    plt.ylabel("Media n_memory")
    plt.title("Media nodi massimi in memoria in funzione della profondità")
    plt.yscale("log")
    plt.legend(loc="upper left", bbox_to_anchor=(1.02, 1))
    plt.tight_layout()
    plt.grid(True)
    plt.show()

    # Tabella 2: media n_memory +/- std_n_memory
    fig, ax = plt.subplots(figsize=size)
    ax.axis("off")
    row_labels = list(media.keys())
    col_labels = [str(d) for d in depth]
    cell_text = []
    for record in media.values():
        row = []
        for m, s in zip(record["media_n_memory"], record["std_n_memory"]):
            row.append(f"{int(round(m))} +/- {int(round(s))}")
        cell_text.append(row)
    table = ax.table(cellText=cell_text, rowLabels=row_labels, colLabels=col_labels, loc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1.2, 1.5)
    plt.title("Tabella media n_memory +/- std_n_memory")
    plt.tight_layout()
    plt.show()

    # Grafico 3: media n_aux_state
    excluded = {"IDDFS", "DLS", "IDAStar Manhattan", "IDAStar Linear Conflict"}
    filtered_records = [record for record in media.values() if record["nome"] not in excluded]
    plt.figure(figsize=size)
    for record in filtered_records:
        x = depth
        y = record["media_n_aux_state"]
        plt.plot(x, y, marker="o", label=record["nome"])
    plt.xlabel("Profondità")
    plt.ylabel("Media n_aux_state")
    plt.title("Media strutture ausiliarie memorizzate in funzione della profondità")
    plt.yscale("log")
    plt.legend(loc="upper left", bbox_to_anchor=(1.02, 1))
    plt.tight_layout()
    plt.grid(True)
    plt.show()

    # Tabella 3: media n_aux_state +/- std_n_aux_state
    fig, ax = plt.subplots(figsize=size)
    ax.axis("off")
    row_labels = [record["nome"] for record in filtered_records]
    col_labels = [str(d) for d in depth]
    cell_text = []
    for record in filtered_records:
        row = []
        for m, s in zip(record["media_n_aux_state"], record["std_n_aux_state"]):
            row.append(f"{int(round(m))} +/- {int(round(s))}")
        cell_text.append(row)
    table = ax.table(cellText=cell_text, rowLabels=row_labels, colLabels=col_labels, loc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1.2, 1.5)
    plt.title("Tabella media n_aux_state +/- std_n_aux_state")
    plt.tight_layout()
    plt.show()
