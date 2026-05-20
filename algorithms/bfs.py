from core.node import Node
from collections import deque
from .base import SearchAlgorithm

class BFS(SearchAlgorithm):
    def __init__(self, problem):
        super().__init__(problem)

    def search(self):
        start_node = Node(self.problem.initial_state)
        n_child=0
        n_expand=0
        max_memory = 0

        queue = deque([start_node]) #coda FIFO
        visited = set() #utile per un controllo veloce
        visited.add(start_node.state) #set stato iniziale come visitato
        max_memory = len(queue)

        while queue:
            current = queue.popleft() #toglie da davanti cioe il primo che entra è il primo che esce
            n_expand+=1
            max_memory = max(max_memory, len(queue))

            if self.problem.goal_test(current.state): #controllo matching con goal
                path, actions = self.reconstruct_path(current)
                return {
                    "path": path,
                    "actions": actions,
                    "cost": len(actions),
                    "n_expand": n_expand,
                    "n_memory": max_memory,
                    "n_aux_state": len(visited)
                }

            for action, next_state,_ in self.problem.successors(current.state):
                if next_state not in visited:
                    visited.add(next_state) #aggiungiamo nuovo stato a i visitati
                    child = Node(next_state, parent=current, action=action) #lo creiamo come nodo figlio
                    queue.append(child) #carica l'elemento in fondo alla coda

        return None