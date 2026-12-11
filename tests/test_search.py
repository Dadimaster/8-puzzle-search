import json
import os
import sys
from collections import deque

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from algorithms.astar import AStar
from algorithms.bfs import BFS
from algorithms.bidirectional_bfs import BidirectionalBFS
from algorithms.dfs import DFS
from algorithms.dls import DLS
from algorithms.idastar import IDAStar
from algorithms.iddfs import IDDFS
from algorithms.ucs import UCS
from config import K
from core.puzzle import Puzzle

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
MOVES = {"UP": -3, "DOWN": 3, "LEFT": -1, "RIGHT": 1}

OPTIMAL_SOLVERS = {
    "BFS": lambda p: BFS(p).search(),
    "UCS": lambda p: UCS(p).search(),
    "IDDFS": lambda p: IDDFS(p, 31).search(),
    "A* Manhattan": lambda p: AStar(p).search(linear=False),
    "A* Linear Conflict": lambda p: AStar(p).search(linear=True),
    "IDA* Manhattan": lambda p: IDAStar(p).search(linear=False),
    "IDA* Linear Conflict": lambda p: IDAStar(p).search(linear=True),
    "Bidirectional BFS": lambda p: BidirectionalBFS(p).search(),
}
ALL_SOLVERS = {
    **OPTIMAL_SOLVERS,
    "DFS": lambda p: DFS(p).search(),
    "DLS": lambda p: DLS(p, 31).search(),
}


def load(depth):
    with open(os.path.join(ROOT, "test", f"test_{depth}.json"), encoding="utf-8") as f:
        return json.load(f)


def apply_actions(state, actions):
    '''Replays a solution: each action moves the blank in that direction.'''
    state = list(state)
    for action in actions:
        zero = state.index(0)
        target = zero + MOVES[action]
        if action in ("LEFT", "RIGHT"):
            assert target // 3 == zero // 3, "move leaves the row"
        assert 0 <= target < 9, "move leaves the board"
        state[zero], state[target] = state[target], state[zero]
    return tuple(state)


@pytest.fixture(scope="module")
def true_distances():
    '''Exact distance to the goal of every reachable state (backward BFS).'''
    puzzle = Puzzle(GOAL, 9)
    distance = {GOAL: 0}
    queue = deque([GOAL])
    while queue:
        state = queue.popleft()
        for _, successor, _ in puzzle.successors(state):
            if successor not in distance:
                distance[successor] = distance[state] + 1
                queue.append(successor)
    return distance


# --- Problem model --------------------------------------------------------

def test_goal_state_is_built_from_size():
    assert Puzzle(GOAL, 9).goal_state == GOAL
    assert Puzzle(range(16), 16).goal_state == tuple(range(1, 16)) + (0,)


def test_successors_of_corner_and_centre():
    puzzle = Puzzle(GOAL, 9)
    assert {a for a, _, _ in puzzle.successors(GOAL)} == {"UP", "LEFT"}
    centre = (1, 2, 3, 4, 0, 5, 6, 7, 8)
    assert len(puzzle.successors(centre)) == 4
    assert all(cost == 1 for _, _, cost in puzzle.successors(centre))


def test_solvability(true_distances):
    puzzle = Puzzle(GOAL, 9)
    assert len(true_distances) == 181440  # half of the 9! permutations
    assert all(puzzle.is_solvable(s) for s in list(true_distances)[:5000])
    assert not puzzle.is_solvable((2, 1, 3, 4, 5, 6, 7, 8, 0))  # one swap: unsolvable


def test_solvability_rule_for_15_puzzle():
    puzzle = Puzzle(tuple(range(1, 16)) + (0,), 16)
    assert puzzle.is_solvable()
    swapped = (2, 1) + tuple(range(3, 16)) + (0,)
    assert not puzzle.is_solvable(swapped)


# --- Heuristics -----------------------------------------------------------

def test_heuristics_are_zero_at_goal():
    puzzle = Puzzle(GOAL, 9)
    assert puzzle.h_manhattan(GOAL) == 0
    assert puzzle.linear_conflict(GOAL) == 0


def test_linear_conflict_counts_tiles_not_pairs():
    puzzle = Puzzle(GOAL, 9)
    # First row 3 2 1: three inverted pairs, but moving two tiles out of the
    # row is enough to solve the conflicts.
    assert puzzle.linear_conflict((3, 2, 1, 4, 5, 6, 7, 8, 0)) == 2
    assert puzzle.tiles_to_remove([2, 1, 0]) == 2
    assert puzzle.tiles_to_remove([0, 2, 1]) == 1
    assert puzzle.tiles_to_remove([0, 1, 2]) == 0
    assert puzzle.tiles_to_remove([]) == 0


def test_heuristics_are_admissible_on_every_state(true_distances):
    '''A* and IDA* are only optimal if h never overestimates the real cost.'''
    puzzle = Puzzle(GOAL, 9)
    for state, distance in true_distances.items():
        manhattan = puzzle.h_manhattan(state)
        assert manhattan <= distance, state
        assert manhattan + K * puzzle.linear_conflict(state) <= distance, state


def test_linear_conflict_is_more_informed_than_manhattan(true_distances):
    puzzle = Puzzle(GOAL, 9)
    improved = sum(1 for s in true_distances if puzzle.linear_conflict(s) > 0)
    # The extra term is positive on 80,040 states (about 44%).
    assert improved > len(true_distances) // 3


# --- Search algorithms ----------------------------------------------------

@pytest.mark.parametrize("name", OPTIMAL_SOLVERS)
@pytest.mark.parametrize("depth", [5, 10])
def test_optimal_solvers_find_optimal_valid_paths(name, depth):
    for problem in load(depth):
        start = tuple(problem["stato_iniziale"])
        result = OPTIMAL_SOLVERS[name](Puzzle(start, 9))

        assert result["cost"] == depth
        assert len(result["actions"]) == depth
        assert apply_actions(start, result["actions"]) == GOAL
        assert result["path"][0] == start and result["path"][-1] == GOAL


@pytest.mark.parametrize("name", ["A* Linear Conflict", "IDA* Linear Conflict"])
def test_hardest_states_are_solved_optimally(name, true_distances):
    '''States where the old pairwise heuristic overestimated the cost.'''
    for state in [(0, 8, 7, 6, 5, 4, 3, 2, 1), (7, 8, 0, 6, 5, 4, 1, 2, 3), (3, 8, 1, 6, 5, 4, 0, 2, 7)]:
        result = OPTIMAL_SOLVERS[name](Puzzle(state, 9))
        assert result["cost"] == true_distances[state]


@pytest.mark.parametrize("name", ALL_SOLVERS)
def test_every_solver_handles_an_already_solved_puzzle(name):
    result = ALL_SOLVERS[name](Puzzle(GOAL, 9))

    assert result["cost"] == 0
    assert result["actions"] == []
    assert {"n_expand", "n_memory", "n_aux_state"} <= result.keys()


@pytest.mark.parametrize("name", ["DFS", "DLS"])
def test_non_optimal_solvers_still_return_valid_paths(name):
    start = tuple(load(5)[0]["stato_iniziale"])
    result = ALL_SOLVERS[name](Puzzle(start, 9))

    assert result["cost"] >= 5
    assert apply_actions(start, result["actions"]) == GOAL


def test_dls_respects_its_limit():
    start = tuple(load(10)[0]["stato_iniziale"])
    assert DLS(Puzzle(start, 9), 9).search() is None
    assert DLS(Puzzle(start, 9), 10).search()["cost"] == 10


def test_bidirectional_bfs_is_optimal_on_random_states(true_distances):
    import random

    rng = random.Random(0)
    for state in rng.sample(sorted(true_distances), 300):
        assert BidirectionalBFS(Puzzle(state, 9)).search()["cost"] == true_distances[state]


def test_test_files_match_their_declared_depth(true_distances):
    for depth in [5, 10, 15, 20, 25, 30, 31]:
        for problem in load(depth):
            assert true_distances[tuple(problem["stato_iniziale"])] == depth
