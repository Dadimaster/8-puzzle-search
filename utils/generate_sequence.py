import random
import json
from core.puzzle import Puzzle
from algorithms.bfs import BFS

def genera_problema_profondita(size, n_mosse):
    """
    Parte dallo stato goal e applica n_mosse casuali valide.
    Restituisce una tupla finale.
    size: lato della griglia (es. 3 per 8-puzzle, 4 per 15-puzzle)
    n_mosse: numero di mosse casuali da applicare
    """
    goal_state = []
    for x in range(1, size * size):
        goal_state.append(x)
    goal_state.append(0)
    stato = goal_state.copy() #genero stato goal (copia per evitare modifiche)

    for _ in range(n_mosse):
        zero_index = stato.index(0)
        row = zero_index // size
        col = zero_index % size

        mosse = []

        if row > 0:
            mosse.append(zero_index - size)   # UP
        if row < size - 1:
            mosse.append(zero_index + size)   # DOWN
        if col > 0:
            mosse.append(zero_index - 1)      # LEFT
        if col < size - 1:
            mosse.append(zero_index + 1)      # RIGHT

        new_zero_index = random.choice(mosse)

        stato[zero_index], stato[new_zero_index] = stato[new_zero_index], stato[zero_index]

    return tuple(stato)


def genera_n_problemi_profondita(n, size, depth, filename=None):
    """
    Genera n problemi a una VERA profondità fissata e li salva in un file JSON.

    Garantisce che ogni problema abbia una soluzione di ESATTAMENTE 'depth' mosse.

    n: numero di problemi da generare
    size: lato della griglia (es. 3 per 8-puzzle, 4 per 15-puzzle)
    depth: profondità vera della soluzione richiesta
    filename: nome del file dove salvare i problemi (default: None, genera automaticamente come "test_[depth].json")

    Restituisce la lista dei problemi generati.
    """
    # Genera automaticamente il nome del file se non specificato
    if filename is None:
        filename = f"test_{depth}.json"

    problemi = []
    stati_generati = set()
    i = 0
    k=0
    while i < n:
        # Generiamo un problema con un numero di mosse casuale (inizialmente depth)
        num_mosse = depth
        stato_iniziale = genera_problema_profondita(size, num_mosse)

        # Verifichiamo che il problema sia risolvibile
        el = size * size
        puzzle_test = Puzzle(stato_iniziale, el)

        if not puzzle_test.is_solvable():
            continue

        # Troviamo la vera profondità usando BFS
        bfs_solver = BFS(puzzle_test)
        result = bfs_solver.search()

        if result is None:
            continue

        vera_profondita = result["cost"]

        # Se la profondità vera corrisponde a quella richiesta, salviamo il problema
        if vera_profondita == depth and stato_iniziale not in stati_generati:
            stati_generati.add(stato_iniziale)
            i += 1
            problemi.append({
                "id": i,
                "size": size,
                "depth": vera_profondita,
                "stato_iniziale": list(stato_iniziale)
            })
            print(f"✓ Problema {i}/{n} generato - Profondità effettiva: {vera_profondita}")

    # Salva i problemi in un file JSON
    with open(filename, 'w') as f:
        json.dump(problemi, f, indent=2)

    print(f"\n✓ {n} problemi a profondità {depth} generati e salvati in '{filename}'")
    return problemi

# 10 15 20 25 30
genera_n_problemi_profondita(n=100, size=3, depth=5)
