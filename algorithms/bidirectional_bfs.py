from .base import SearchAlgorithm
from core.node import Node
from collections import deque

class BidirectionalBFS(SearchAlgorithm):
    def __init__(self, problem):
        super().__init__(problem)

    def reconstruct_backward_path(self, node):
        '''ricostruisce il path per bfs che parte da goal'''
        path = []
        actions = []

        while node is not None:
            path.append(node.state)
            actions.append(node.action)
            node = node.parent

        return path, actions[:-1]

    def opposite_action(self, action): #azioni opposte perche andiamo a ritroso da goal
        opposites = {
            "UP": "DOWN",
            "DOWN": "UP",
            "LEFT": "RIGHT",
            "RIGHT": "LEFT"
        }
        return opposites[action]

    def merge_paths(self, meet_forward, meet_backward):
        '''dato il nodo di incontro da entrambi i versi ricostruisce il path completo e le azioni'''
        path_f, actions_f = self.reconstruct_path(meet_forward)
        path_b, actions_b = self.reconstruct_backward_path(meet_backward)

        # path_b parte dal meeting state e va verso il goal
        # il primo stato è duplicato, quindi lo salto
        full_path = path_f + path_b[1:]

        # le azioni backward vanno invertite e ribaltate
        actions_b = [self.opposite_action(a) for a in actions_b]
        full_actions = actions_f + actions_b

        return full_path, full_actions

    def expand_frontier(self, queue, visited_this, visited_other):# visited_this: dizionario degli stati visitati da questo lato
                                                            #visited_other: dizionario degli stati visitati dall’altro lato
        if not queue:
            return None, 0

        current = queue.popleft() #estrae nodo più vecchio dato che è bfs
        n_exspand = 1

        for action, next_state, step_cost in self.problem.successors(current.state):
            if next_state not in visited_this: #Controlli che questo stato non sia già stato visitato da questo lato della ricerca.
                child = Node(
                    next_state,
                    parent=current,
                    action=action,
                    cost=current.cost + step_cost,
                    depth=current.depth + 1
                )
                visited_this[next_state] = child
                queue.append(child)

                if next_state in visited_other: #ontrolli se lo stato appena generato è già stato visitato dall’altro lato
                    return (child, visited_other[next_state]), n_exspand

        return None,n_exspand

    def search(self):
        start_node = Node(self.problem.initial_state, cost=0, depth=0) #punto di partenza della BFS forward
        goal_node = Node(self.problem.goal_state, cost=0, depth=0) #punto di partenza della BFS backward

        if self.problem.initial_state == self.problem.goal_state: #stato iniziale già uguale al goal
            return {
                "path": [self.problem.initial_state],
                "actions": [],
                "cost": 0,
                "n_expand": 0,
                "n_memory": 2,
                "n_aux_state": 2
            }

        queue_f = deque([start_node]) #crei le due code
        queue_b = deque([goal_node])

        visited_f = {start_node.state: start_node} #dizionari stati già visiati come in bfs
        visited_b = {goal_node.state: goal_node}

        n_exspand = 0
        max_memory = len(queue_f) + len(queue_b)

        while queue_f and queue_b:
            result, exspanded = self.expand_frontier(queue_f, visited_f, visited_b) #espansione nodo forward
            n_exspand += exspanded
            max_memory = max(max_memory, len(queue_f) + len(queue_b))
            if result is not None:
                meet_forward, meet_backward = result
                path, actions = self.merge_paths(meet_forward, meet_backward)
                return {
                    "path": path,
                    "actions": actions,
                    "cost": len(actions),
                    "n_expand": n_exspand,
                    "n_memory": max_memory,
                    "n_aux_state": len(visited_f) + len(visited_b)
                }

            result, exspanded = self.expand_frontier(queue_b, visited_b, visited_f) #espande nodo beckward
            n_exspand += exspanded
            max_memory = max(max_memory, len(queue_f) + len(queue_b))
            if result is not None:
                meet_backward, meet_forward = result
                path, actions = self.merge_paths(meet_forward, meet_backward) #unisce i path
                return {
                    "path": path,
                    "actions": actions,
                    "cost": len(actions),
                    "n_expand": n_exspand,
                    "n_memory": max_memory,
                    "n_aux_state": len(visited_f) + len(visited_b)
                }

        return None