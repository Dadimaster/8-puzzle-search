from .base import SearchAlgorithm
from core.node import Node

class DLS(SearchAlgorithm):
    def __init__(self, problem, limit):
        super().__init__(problem)
        self.limit = limit
        self.n_expand = 0
        self.max_memory = 0


    def is_in_path(self, node, state):
        '''controlla se uno stato è già presente nel path'''
        while node is not None:
            if node.state == state:
                return True
            node = node.parent
        return False

    def recursive_dls(self, node, limit):
        '''risolve dfs in maniera ricorsiva aumentando la profodnita'''
        self.n_expand += 1
        self.max_memory = max(self.max_memory, node.depth + 1)
        if self.problem.goal_test(node.state):
            return node

        if limit == 0:
            return None

        for action, next_state, step_cost in self.problem.successors(node.state):
            if not self.is_in_path(node, next_state):
                child = Node(
                    next_state,
                    parent=node,
                    action=action,
                    cost=node.cost + step_cost,
                    depth=node.depth + 1
                )

                result = self.recursive_dls(child, limit - 1) #espande un livello alla volta usando limit come count per la profondità
                if result is not None:
                    return result

        return None

    def search(self):
        '''chiama la funzione che risolve in maniera ricorsiva il problema e restituisce risultati'''
        self.n_expand = 0
        self.max_memory = 0
        start_node = Node(self.problem.initial_state, depth=0, cost=0)
        result = self.recursive_dls(start_node, self.limit) #chiama funzione aggiuntiva per dfs

        if result is not None:
            path, actions = self.reconstruct_path(result)
            return {
                "path": path,
                "actions": actions,
                "cost": len(actions),
                "n_expand": self.n_expand,
                "n_memory": self.max_memory,
                "n_aux_state": 0
            }

        return None