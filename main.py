import json
import statistics
from core.puzzle import Puzzle
from algorithms.bfs import BFS
from algorithms.dfs import DFS
from algorithms.dls import DLS
from algorithms.iddfs import IDDFS
from algorithms.ucs import UCS
from algorithms.astar import AStar
from algorithms.bidirectional_bfs import BidirectionalBFS
from algorithms.idastar import IDAStar
from config import *
from utils.plotting import plot_costs, plot_media



#v=[5,10,15,20,25,30,31]
v=[5, 10]
names=["DFS","BFS","UCS","IDDFS","DLS","AStar Manhattan","AStar Linear Conflict","IDAStar Manhattan","IDAStar Linear Conflict","Bidirectional"]
media={}
out=[]

for j in v:
    file_path= "/Users/diego/Documents/MAGISTRALE/AI/Project_v4/test/test_"+str(j)+".json"
    with open(file_path, "r", encoding="utf-8") as f:
        dati = json.load(f)
        n_depth = dati[0]["depth"]
    el = len(dati)
    stima_finale = {}  # creo dizionario risultati per plotting finale
    for i in range(el):
        #print(i)

        initial_state = dati[i]["stato_iniziale"]
        problem = Puzzle(initial_state,el=9)  # chiamo classe puzzle in \core\puzzle.py

        # creo una lista d contenente i dati per ogni algoritmo in modo da eseguirli in maniera itterativa
        solvers = [
            ("DFS", DFS(problem), {}),
            ("BFS", BFS(problem), {}),
            ("UCS", UCS(problem), {}),
            ("IDDFS", IDDFS(problem, DEFAULT_IDDFS_MAX_DEPTH), {}),
            ("DLS", DLS(problem, DEFAULT_DLS_LIMIT), {}),
            ("AStar Manhattan", AStar(problem), {"linear": False}),
            ("AStar Linear Conflict", AStar(problem), {"linear": True}),
            ("IDAStar Manhattan", IDAStar(problem), {"linear": False}),
            ("IDAStar Linear Conflict", IDAStar(problem), {"linear": True}),
            ("Bidirectional", BidirectionalBFS(problem), {})
        ]

        for name, solver, kwargs in solvers:
            result = solver.search(**kwargs) if kwargs else solver.search()  # non tutti i metodi risolutivi vogliono l'argomento
            # print("+1")
            if result is None:  # a volte dls e simili non trovano soluzione e restituiscono none
                print(f"{name} non ha trovato una soluzione")
                continue

            if name not in stima_finale:  # aggiungo chiave (nome algoritmo) per ogni nuovo algoritmo
                stima_finale[name] = {"nome": name, "costo": [], "n_expand": [], "n_memory": [], "n_aux_state": []}
            stima_finale[name]["costo"].append(result["cost"])  # poi appendo costo di quel tentativo
            stima_finale[name]["n_expand"].append(result["n_expand"])  # poi appendo figlio generati di quel tentativo
            stima_finale[name]["n_memory"].append(result["n_memory"])
            stima_finale[name]["n_aux_state"].append(result["n_aux_state"])



    for record in stima_finale.values():  # printo i 3 parametri per ogni algoritmo
        print(record["nome"])
        print("costo:",record["costo"])
        print("n_expand:",record["n_expand"])
        print("n_memory:",record["n_memory"])
        print("n_aux_state:",record["n_aux_state"])
#         out.append(record["nome"])
#         out.append(f"costo:{record["costo"]}")
#         out.append(f"n_expand:{record["n_expand"]}")
#         out.append(f"n_memory:{record["n_memory"]}")
#         out.append(f"n_aux_state:{record["n_aux_state"]}")
#
#     with open(f"dati_{j}.txt", "w", encoding="utf-8") as f:
#         f.write("\n".join(out))
#
# f.close()

    for n in names:
        if n not in stima_finale:
            continue
        med_costo = sum(stima_finale[n]["costo"]) / el
        med_n_expand = sum(stima_finale[n]["n_expand"]) // el
        med_n_memory = sum(stima_finale[n]["n_memory"]) // el
        med_n_aux_state = sum(stima_finale[n]["n_aux_state"]) // el
        std_n_expand = statistics.pstdev(stima_finale[n]["n_expand"])  # calcola deviazione standard
        std_n_memory = statistics.pstdev(stima_finale[n]["n_memory"])
        std_n_aux_state = statistics.pstdev(stima_finale[n]["n_aux_state"])
        if n not in media:
            media[n] = {
                "nome": n,
                "media_costo": [],
                "media_n_expand": [],
                "media_n_memory": [],
                "media_n_aux_state": [],
                "std_n_expand": [],
                "std_n_memory": [],
                "std_n_aux_state": []
            }
        media[n]["media_costo"].append(med_costo)
        media[n]["media_n_expand"].append(med_n_expand)
        media[n]["media_n_memory"].append(med_n_memory)
        media[n]["media_n_aux_state"].append(med_n_aux_state)
        media[n]["std_n_expand"].append(std_n_expand)
        media[n]["std_n_memory"].append(std_n_memory)
        media[n]["std_n_aux_state"].append(std_n_aux_state)

    #plot_costs(stima_finale,n_depth)  # chiamo funzione plotting in \utils\plotting


plot_media(media, v)
