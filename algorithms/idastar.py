import math

from .base import SearchAlgorithm
from core.node import Node
from config import K


class IDAStar(SearchAlgorithm):
    def __init__(self, problem):
        super().__init__(problem)

    def _heuristic(self, state, linear=False):
        '''calcolo euristica in diversi casi'''
        h = self.problem.h_manhattan(state)
        if linear:
            h += K * self.problem.linear_conflict(state)
        return h

    def _search(self, node, bound, linear=False):
        f = node.cost + node.h
        n_expand = 1
        max_memory = node.depth + 1

        if f > bound: #bound definisce il costo massimo
            return f, None, n_expand, max_memory

        if self.problem.goal_test(node.state): #testo il goal
            return True, node, n_expand, max_memory

        min_bound = math.inf

        for action, next_state, step_cost in self.problem.successors(node.state): #creo i sucessori
            if self.is_in_path(node, next_state): #controllo se lo stato è già nel percorso
                continue

            h = self._heuristic(next_state, linear)
            child = Node( #creo nuovo nodo figlio se non è in path
                next_state,
                parent=node,
                action=action,
                cost=node.cost + step_cost,
                depth=node.depth + 1,
                h=h
            )

            result, solution, child_expand, child_memory = self._search(child, bound, linear)
            n_expand += child_expand
            max_memory = max(max_memory, child_memory)

            if result is True:
                return True, solution, n_expand, max_memory

            if result < min_bound: #aggiorni al minimo valore di bound
                min_bound = result

        return min_bound, None, n_expand, max_memory

    def is_in_path(self, node, state):
        '''cintrolla che il nodo sia nel path'''
        while node is not None:
            if node.state == state:
                return True
            node = node.parent
        return False

    def search(self, linear=False):
        n_expand = 0
        max_memory = 1

        start_h = self._heuristic(self.problem.initial_state, linear)
        start_node = Node(
            self.problem.initial_state,
            parent=None,
            action=None,
            cost=0,
            depth=0,
            h=start_h
        )

        bound = start_node.f #settiamo costo max come f iniziale

        while True:
            result, solution, iteration_expand, iteration_memory = self._search(start_node, bound, linear)
            n_expand += iteration_expand
            max_memory = max(max_memory, iteration_memory)

            if result is True:
                path, actions = self.reconstruct_path(solution)
                return {
                    "path": path,
                    "actions": actions,
                    "cost": solution.cost,
                    "n_expand": n_expand,
                    "n_memory": max_memory,
                    "n_aux_state": 0
                }

            if result == math.inf:
                return None

            bound = result