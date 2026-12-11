import argparse
import json
import os
import statistics
import time

from core.puzzle import Puzzle
from algorithms.bfs import BFS
from algorithms.dfs import DFS
from algorithms.dls import DLS
from algorithms.iddfs import IDDFS
from algorithms.ucs import UCS
from algorithms.astar import AStar
from algorithms.bidirectional_bfs import BidirectionalBFS
from algorithms.idastar import IDAStar
from config import DEFAULT_DLS_LIMIT, DEFAULT_IDDFS_MAX_DEPTH

TEST_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test")
AVAILABLE_DEPTHS = [5, 10, 15, 20, 25, 30, 31]

# nome -> funzione che, dato il problema, esegue la ricerca
SOLVERS = {
    "DFS": lambda p: DFS(p).search(),
    "BFS": lambda p: BFS(p).search(),
    "UCS": lambda p: UCS(p).search(),
    "IDDFS": lambda p: IDDFS(p, DEFAULT_IDDFS_MAX_DEPTH).search(),
    "DLS": lambda p: DLS(p, DEFAULT_DLS_LIMIT).search(),
    "AStar Manhattan": lambda p: AStar(p).search(linear=False),
    "AStar Linear Conflict": lambda p: AStar(p).search(linear=True),
    "IDAStar Manhattan": lambda p: IDAStar(p).search(linear=False),
    "IDAStar Linear Conflict": lambda p: IDAStar(p).search(linear=True),
    "Bidirectional": lambda p: BidirectionalBFS(p).search(),
}

METRICS = ["n_expand", "n_memory", "n_aux_state"]


def load_problems(depth):
    '''carica i problemi di test con soluzione ottima di profondità depth'''
    with open(os.path.join(TEST_DIR, f"test_{depth}.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def run_depth(depth, algorithms, limit=None):
    '''esegue gli algoritmi su tutti i problemi di una profondità e raccoglie le metriche'''
    problems = load_problems(depth)[:limit]
    results = {name: {"costo": [], **{m: [] for m in METRICS}, "non_risolti": 0, "tempo": 0.0}
               for name in algorithms}

    for problem_data in problems:
        problem = Puzzle(problem_data["stato_iniziale"], el=9)

        for name in algorithms:
            start = time.perf_counter()
            result = SOLVERS[name](problem)
            results[name]["tempo"] += time.perf_counter() - start

            if result is None:  # DLS può non trovare soluzione entro il limite
                results[name]["non_risolti"] += 1
                continue

            results[name]["costo"].append(result["cost"])
            for metric in METRICS:
                results[name][metric].append(result[metric])

    return len(problems), results


def summarise(values):
    '''media e deviazione standard (0 se non ci sono valori)'''
    if not values:
        return 0, 0
    return statistics.mean(values), statistics.pstdev(values)


def main():
    parser = argparse.ArgumentParser(
        description="Confronta algoritmi di ricerca sull'8-puzzle a diverse profondità della soluzione ottima."
    )
    parser.add_argument("--depths", type=int, nargs="+", default=[5, 10, 15, 20],
                        choices=AVAILABLE_DEPTHS, help="profondità da analizzare (default: 5 10 15 20)")
    parser.add_argument("--algorithms", nargs="+", default=list(SOLVERS), choices=list(SOLVERS),
                        metavar="NAME", help="algoritmi da eseguire (default: tutti)")
    parser.add_argument("--limit", type=int, default=None,
                        help="numero massimo di problemi per profondità (default: tutti)")
    parser.add_argument("--plots", metavar="DIR", default=None,
                        help="salva i grafici come PNG in DIR invece di mostrarli")
    parser.add_argument("--no-plots", action="store_true", help="non generare grafici")
    args = parser.parse_args()

    media = {}

    for depth in args.depths:
        n_problems, results = run_depth(depth, args.algorithms, args.limit)
        print(f"\n=== Depth {depth} ({n_problems} problems) ===")
        print(f"{'Algorithm':<24}{'mean cost':>10}{'optimal':>9}{'expanded':>14}"
              f"{'max memory':>12}{'aux states':>12}{'time (s)':>10}")

        for name in args.algorithms:
            r = results[name]
            optimal = sum(1 for c in r["costo"] if c == depth)
            mean_cost, _ = summarise(r["costo"])
            stats = {m: summarise(r[m]) for m in METRICS}
            print(f"{name:<24}{mean_cost:>10.2f}{optimal:>5}/{n_problems:<3}"
                  f"{stats['n_expand'][0]:>14.0f}{stats['n_memory'][0]:>12.0f}"
                  f"{stats['n_aux_state'][0]:>12.0f}{r['tempo']:>10.2f}")
            if r["non_risolti"]:
                print(f"  {name}: {r['non_risolti']} problems not solved")

            record = media.setdefault(name, {
                "nome": name, "media_costo": [],
                **{f"media_{m}": [] for m in METRICS},
                **{f"std_{m}": [] for m in METRICS},
            })
            record["media_costo"].append(mean_cost)
            for m in METRICS:
                record[f"media_{m}"].append(stats[m][0])
                record[f"std_{m}"].append(stats[m][1])

    if not args.no_plots:
        from utils.plotting import plot_media  # matplotlib serve solo per i grafici
        plot_media(media, args.depths, output_dir=args.plots)


if __name__ == "__main__":
    main()
