from .base import SearchAlgorithm
from .dls import DLS

class IDDFS(SearchAlgorithm):
    def __init__(self, problem, max_depth):
        super().__init__(problem)
        self.problem = problem
        self.max_depth = max_depth

    def search(self):
        total_expand = 0
        max_memory = 0

        for limit in range(self.max_depth + 1):
            solver = DLS(self.problem, limit) #chiama DLS in maniera ricorsiva aumentando la profondità massima ad ogni iterazione
            result = solver.search()

            total_expand += solver.n_expand
            max_memory = max(max_memory, solver.max_memory)

            if result is not None:
                result["limit_found"] = limit
                result["n_expand"] = total_expand
                result["n_memory"] = max_memory
                result["n_aux_state"] = 0
                return result

        return None