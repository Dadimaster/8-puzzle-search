from core.node import Node
from .base import SearchAlgorithm

class DFS(SearchAlgorithm):
    def __init__(self, problem): # problem è un oggetto di tipo puzzle
        super().__init__(problem)

    def search(self):
        '''trova la soluzione del probelma passato con DFS'''
        start_node = Node(self.problem.initial_state)
        n_expand = 0
        max_memory = 0

        stack = [start_node]
        visited = set() #evita di visitare più volte lo stesso stato
        max_memory = len(stack)

        while stack:
            current = stack.pop() #estrare l'ultimo nodo inserito

            if current.state in visited: #controllo se lo stato è gia stato visitato
                #print("change branc")
                continue

            visited.add(current.state) #lo marca come visitato, da quel momento non verrà più espanso
            n_expand += 1
            max_memory = max(max_memory, len(stack))

            if self.problem.goal_test(current.state): #se è stata trovata la soluzione
                path, actions = self.reconstruct_path(current)
                return {
                    "path": path,
                    "actions": actions,
                    "cost": len(actions),
                    "n_expand": n_expand,
                    "n_memory": max_memory,
                    "n_aux_state": len(visited)
                }

            successors = self.problem.successors(current.state)

            # reverse per mantenere un ordine di visita coerente
            for action, next_state,_ in reversed(successors): #inverte l'ordine dei sucessori in quanro DFS espande il primo mentre lo stack se no estrarrebbe l'ultimo
                if next_state not in visited:
                    child = Node(next_state, parent=current, action=action) #crea nodo
                    stack.append(child)

            max_memory = max(max_memory, len(stack))

        return None