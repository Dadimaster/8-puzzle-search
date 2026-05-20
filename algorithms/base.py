class SearchAlgorithm:
    def __init__(self, problem):
        self.problem = problem #elemento di classe puzzle

    def reconstruct_path(self, node):  #node->is the solution
        path = []
        actions = []

        while node is not None: # node none è il max heap
            path.append(node.state)
            actions.append(node.action)
            node = node.parent # in modo ricorsivo risale nell'albero

        path.reverse() #ordina dal primo all'ultimo
        actions.reverse()
        return path, actions[1:]