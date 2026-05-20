import heapq
import itertools

from core.node import Node
from config import K
from .base import SearchAlgorithm


class AStar(SearchAlgorithm):
    def __init__(self, problem):
        super().__init__(problem)
        self.counter = itertools.count()

    def search(self, linear=False):
        start_h = self.problem.h_manhattan(self.problem.initial_state) #calcolo h manhattan
        if linear:
            start_h += K * self.problem.linear_conflict(self.problem.initial_state) #calcolo h manhattan+linear

        start_node = Node(self.problem.initial_state, cost=0, h=start_h)

        n_exspand=0
        priority_queue = []
        heapq.heappush(priority_queue, (start_node.f, next(self.counter), start_node))
        #inserisce il nodo iniziale nella cosa, in caso di stesso f ordina in base a un counter next(self.counter)
        #ordina in base a f minore

        best_cost = {self.problem.initial_state: 0}
        max_memory = len(priority_queue)

        while priority_queue:
            _, _, current = heapq.heappop(priority_queue) #estrae l'elemento con f minore

            if current.cost > best_cost[current.state]: #per ogi stato si tiene traccia del miglior costo
                continue

            n_exspand += 1
            max_memory = max(max_memory, len(priority_queue))

            if self.problem.goal_test(current.state):
                path, actions = self.reconstruct_path(current)
                return {
                    "path": path,
                    "actions": actions,
                    "cost": current.cost,
                    "n_expand": n_exspand,
                    "n_memory": max_memory,
                    "n_aux_state": len(best_cost) #struttura ausiliare che contiene gli stati 
                }

            for action, next_state, step_cost in self.problem.successors(current.state):
                new_cost = current.cost + step_cost #step_cost=1

                if next_state not in best_cost or new_cost < best_cost[next_state]: #Serve a memorizzare il miglior costo reale raggiunto per quello stato.
                    #stesso stato, stessa h, quindi usiamo solo cost (g)
                    best_cost[next_state] = new_cost

                    h = self.problem.h_manhattan(next_state) #calcolo nuove euristiche
                    if linear:
                        h += K * self.problem.linear_conflict(next_state)

                    child = Node(
                        next_state,
                        parent=current,
                        action=action,
                        cost=new_cost,
                        h=h,
                        depth=current.depth + 1
                    )

                    #if n_child%100000==0: print("n_child:", n_child) #utile solo per sapere le tempistiche
                    heapq.heappush(priority_queue, (child.f, next(self.counter), child)) #inserisce nuovo nodo nella coda

        return None