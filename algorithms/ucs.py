from .base import SearchAlgorithm
import itertools
from core.node import Node
import heapq

class UCS(SearchAlgorithm):
    def __init__(self, problem):
        super().__init__(problem)

        self.problem = problem
        self.counter = itertools.count() #serve per ordine a parità di prezzo

    def search(self):
        start_node = Node(self.problem.initial_state, cost=0)
        n_expand = 0
        max_memory = 0

        priority_queue = []
        heapq.heappush(priority_queue, (0, next(self.counter), start_node))
        # 0 = priorità del nodo, in UCS è il costo
        #next(self.counter) = contatore progressivo
        #start_node = il nodo vero e proprio

        best_cost = {self.problem.initial_state: 0} #dizionario stato: costo
        max_memory = len(priority_queue)

        while priority_queue:
            current_cost, _, current = heapq.heappop(priority_queue) #estrae nodo con costo minore

            if current_cost > best_cost[current.state]: #se c'è un costo migliore evita e va avanti
                continue

            n_expand += 1
            max_memory = max(max_memory, len(priority_queue))

            if self.problem.goal_test(current.state):
                path, actions = self.reconstruct_path(current)
                return {
                    "path": path,
                    "actions": actions,
                    "cost": current.cost,
                    "n_expand": n_expand,
                    "n_memory": max_memory,
                    "n_aux_state": len(best_cost)
                }

            for action, next_state, step_cost in self.problem.successors(current.state):
                new_cost = current.cost + step_cost #calcolo costo nodo

                if next_state not in best_cost or new_cost < best_cost[next_state]: #crea nuovi stati solo se il costo è minore o stato non c'è
                    best_cost[next_state] = new_cost
                    child = Node(next_state, parent=current, action=action, cost=new_cost)
                    heapq.heappush(priority_queue, (new_cost, next(self.counter), child))

        return None