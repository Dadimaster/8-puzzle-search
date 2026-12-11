# 8-puzzle search algorithms

[![tests](https://github.com/Dadimaster/8-puzzle-search/actions/workflows/tests.yml/badge.svg)](https://github.com/Dadimaster/8-puzzle-search/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-3776AB?logo=python&logoColor=white)

Ten uninformed and informed search strategies implemented from scratch in
Python and compared on the 8-puzzle, from DFS to IDA* and bidirectional BFS.

Exam project for the *Artificial Intelligence* course (Prof. Giorgio Fumera),
MSc in Computer Engineering, Cybersecurity and Artificial Intelligence,
University of Cagliari, A.Y. 2025/2026.

## Algorithms

| Family | Algorithm | Optimal | Notes |
| --- | --- | :---: | --- |
| Uninformed | Depth-First Search (DFS) | no | stack-based graph search with a visited set |
| Uninformed | Breadth-First Search (BFS) | yes | FIFO queue with a visited set |
| Uninformed | Uniform-Cost Search (UCS) | yes | priority queue on path cost |
| Uninformed | Depth-Limited Search (DLS) | no | recursive, avoids cycles on the current path, limit 31 (the 8-puzzle diameter) |
| Uninformed | Iterative Deepening DFS (IDDFS) | yes | memory linear in the depth |
| Uninformed | Bidirectional BFS | yes | searches from start and goal at the same time |
| Informed | A* with Manhattan distance | yes | |
| Informed | A* with Manhattan + Linear Conflict | yes | |
| Informed | IDA* with Manhattan distance | yes | |
| Informed | IDA* with Manhattan + Linear Conflict | yes | |

Each run reports three metrics:

- **expanded nodes**
- **maximum nodes kept in memory**
- **auxiliary states stored** (explored set, visited dictionaries)

## Validation and fixes

We re-checked the original code from scratch before publishing it. The test
suite in [`tests/`](tests/test_search.py) computes the exact distance to the
goal of **all 181,440 solvable states** with a backward BFS. It then uses
those distances as ground truth.

**Linear Conflict was not admissible.** The original heuristic added 2 moves
for every *pair* of tiles in conflict on a row or column. With three
reversed tiles in a line (for example `3 2 1`) that counts three pairs, while
moving two tiles out of the line is enough. The exhaustive check found
7 states where the heuristic overestimated the real cost. The worst case was
`0 8 7 / 6 5 4 / 3 2 1`: real distance 28, estimate 32. On some of these
states IDA* with Linear Conflict returned non-optimal solutions (cost 32
instead of 28).

We now compute the conflict term per line as the minimum number of tiles to
move out of the line: the line length minus the longest increasing
subsequence of the goal positions. The heuristic never overestimates on any
of the 181,440 states, and IDA* and A* are optimal again.

Other fixes:

- `algorithms/__initi__.py` renamed to `__init__.py`.
- Bidirectional BFS now reports its metrics when the start is already the goal.
- `plot_costs` used a metric that does not exist (`n_child`).
- `utils/generate_sequence.py` no longer writes test files when imported.
- `main.py` is now a command-line tool. It checks how many solutions are
  optimal and can save the plots as PNG files.

## Results

Mean values over the test sets in [`test/`](test), produced with
`python main.py --plots docs/results`. Every problem in a file has a known
optimal solution depth *d*: 20 problems at depth 5 and 100 at each other
depth. The tests check those depths. *Optimal* counts the solutions of optimal
cost over all 320 problems. *Time* is the total for the 100 problems at depth
20 on a cloud container.

| Algorithm | Expanded, d=5 | d=10 | d=15 | d=20 | Max in memory, d=20 | Optimal | Time, d=20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BFS | 47 | 613 | 6,572 | 48,146 | 17,587 | 320/320 | 11.9 s |
| UCS | 47 | 613 | 6,572 | 48,146 | 17,587 | 320/320 | 16.1 s |
| IDDFS | 98 | 1,721 | 27,196 | 402,557 | 21 | 320/320 | 52.9 s |
| Bidirectional BFS | 10 | 54 | 224 | 711 | 454 | 320/320 | 0.1 s |
| A* Manhattan | 6 | 19 | 93 | 390 | 234 | 320/320 | 0.2 s |
| A* Linear Conflict | 6 | 17 | 63 | 251 | 154 | 320/320 | 0.3 s |
| IDA* Manhattan | 9 | 29 | 157 | 749 | 21 | 320/320 | 0.2 s |
| IDA* Linear Conflict | 9 | 27 | 103 | 456 | 21 | 320/320 | 0.3 s |
| DFS | 103,526 | 134,782 | 148,544 | 147,207 | 71,349 | 0/320 | 39.0 s |
| DLS | 125,042 | 375,673 | 377,823 | 996,208 | 32 | 1/320 | 162.0 s |

- **A\* with Linear Conflict** expands the fewest nodes: 251 at depth 20, against
  48,146 for BFS.
- **IDA\*** and **IDDFS** keep only the current path in memory (21 nodes at
  depth 20). IDA\* with Linear Conflict expands about 880 times fewer nodes than IDDFS.
- At depth 20, **Linear Conflict** cuts the expanded nodes by 36% (A\*) and
  39% (IDA\*) compared with Manhattan distance alone.
- **DFS** returns paths tens of thousands of moves long. **DLS** returns paths close to
  its limit of 31 moves, and it is the slowest algorithm because it only avoids
  cycles on the current path.

In the plots BFS and UCS overlap (with unit costs they expand the same nodes),
and so do IDDFS and IDA\* in the memory plot.

![Expanded nodes](docs/results/expanded_nodes.png)
![Maximum nodes in memory](docs/results/max_nodes_in_memory.png)

## Usage

```bash
pip install -r requirements.txt
python main.py                                    # depths 5 10 15 20, all algorithms
python main.py --depths 25 30 --algorithms "AStar Linear Conflict" "IDAStar Linear Conflict" Bidirectional
python main.py --limit 10 --plots results/        # 10 problems per depth, save plots
python -m utils.generate_sequence 20 -n 100       # new test set with optimal depth 20
```

DFS, DLS and IDDFS slow down quickly with depth. Beyond depth 20, run them
on a subset with `--limit` or leave them out with `--algorithms`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The suite covers:

- the problem model: successors, goal and solvability, including the 15-puzzle rule
- admissibility of both heuristics on every 8-puzzle state
- that every optimal algorithm returns a valid path of optimal cost
- the depth limit of DLS
- the test sets themselves: every problem must have exactly the declared optimal depth

## Report

The full project report is in
[docs/Relazione_8_puzzle.pdf](docs/Relazione_8_puzzle.pdf) (in Italian). It
covers the problem model, each algorithm, how the test sets were generated
and the analysis of the results. It describes the code as submitted for the
exam, before the fixes listed in [Validation and fixes](#validation-and-fixes).

## Project structure

```text
core/        Puzzle model (successors, solvability, heuristics) and search Node
algorithms/  One module per search strategy
utils/       Test set generation, plotting, path printing
test/        JSON test sets grouped by optimal solution depth
tests/       pytest suite
docs/        Project report (PDF, Italian) and benchmark plots
main.py      Benchmark command-line tool
```

Code comments are in Italian, the language the course was taught in.

## Authors

- Davide Mastromatteo ([@Dadimaster](https://github.com/Dadimaster))
- Diego Carta ([@Die08](https://github.com/Die08))
