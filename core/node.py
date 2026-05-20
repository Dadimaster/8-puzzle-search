class Node:
    def __init__(self, state, parent=None, action=None, cost=0, depth=0, h=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.depth = depth
        self.cost = cost
        self.h = h
        self.f = self.cost + self.h