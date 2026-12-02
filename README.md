# Petri Net Analysis Framework

A comprehensive Python framework for analyzing 1-safe Petri Nets using various graph traversal algorithms and symbolic techniques. This project implements multiple approaches to compute reachable markings, detect deadlocks, and optimize linear objective functions over the state space.

## Overview

This framework provides a suite of tools for analyzing Petri Nets, a mathematical modeling language used to describe distributed systems, concurrent processes, and workflow systems. The implementation focuses on **1-safe Petri Nets**, where each place can hold at most one token.

The framework supports:
- **Task 1**: Loading and parsing Petri Nets from PNML (Petri Net Markup Language) files
- **Task 2**: Computing reachable markings using BFS and DFS algorithms
- **Task 3**: Symbolic reachability analysis using Binary Decision Diagrams (BDDs)
- **Task 4**: Detecting deadlock states in the reachable set
- **Task 5**: Optimizing linear objective functions over reachable markings
## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Create and activate a virtual environment (recommended):
```bash
python -m venv .venv
source .venv/bin/activate  # On macOS/Linux
# or
.venv\Scripts\activate  # On Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Required Dependencies

The project requires the following Python packages:
- `numpy`: Numerical computing for matrix operations
- `dd`: Decision diagram library for symbolic computation
- `pytest`: Testing code

## Usage

### Running the Main Script

The `run.py` file provides a complete demonstration:

```bash
python run.py
```

This will:
1. Load the example Petri Net from `testcases/all_task/test_1/example.pnml`
2. Display the parsed Petri Net structure
3. Run BFS to compute and display all reachable markings
4. Run DFS to compute and display all reachable markings
5. Build a BDD representation of the state space and display the symbolic expression
6. Check for deadlock states in the reachable set
7. Optimize a linear objective function over the reachable markings

## Testing

The project includes a comprehensive test suite with 35 tests covering all five tasks.
### Running Code
```
python3 run.py testcases/all_task/test_1/example.pnml
```

### Running All Tests

```bash
python -m pytest script_test/ -v
```

### Performance Benchmarking

Run tests with comprehensive performance measurement:

```bash
# Run all tests with benchmark
python -m pytest script_test/ -v --benchmark
```

This outputs:
- Average time and memory per task
- Individual test results for each task
- BFS vs DFS comparison
- Explicit vs Symbolic method comparison
- Detailed results saved to `benchmark_results.json`

### Running Tests by Task

```bash
# Task 1: Petri Net parsing (6 tests)
python -m pytest script_test/test_task1_petrinet.py -v

# Task 2: BFS reachability (5 tests)
python -m pytest script_test/test_task2_bfs.py -v

# Task 2: DFS reachability (5 tests)
python -m pytest script_test/test_task2_dfs.py -v

# Task 3: BDD reachability (6 tests)
python -m pytest script_test/test_task3_bdd.py -v

# Task 4: Deadlock detection (6 tests)
python -m pytest script_test/test_task4_deadlock.py -v

# Task 5: Optimization (7 tests)
python -m pytest script_test/test_task5_optimization.py -v
```

### Running a Specific Test

```bash
python -m pytest script_test/test_task1_petrinet.py::test_001 -v
```

### Test Structure

Each test loads a PNML file from the `testcases/` directory and verifies the output against expected results. Test cases are organized by task:

- **testcases/task1/**: PNML parsing tests with expected output files
- **testcases/task2/**: BFS/DFS reachability tests
- **testcases/task3/**: BDD reachability tests
- **testcases/task4/**: Deadlock detection tests
- **testcases/task5/**: Optimization tests
- **testcases/all_task/**: Combined integration test

## Test Status

![All Tests Passed](asset/test_passed.png)

All 35 tests across 5 tasks have passed successfully.

## Project Structure

```
Mathmodeling/
├── src/                     # Source code modules
│   ├── task1.py             # Task 1: Petri Net parser and representation
│   ├── task2.py             # Task 2: BFS and DFS reachability analysis
│   ├── task3.py             # Task 3: BDD-based symbolic reachability
│   ├── task4.py             # Task 4: Deadlock detection
│   └── task5.py             # Task 5: Marking optimization
├── script_test/             # Test suite
│   ├── test_task1_petrinet.py      # Tests for PNML parsing (6 tests)
│   ├── test_task2_bfs.py           # Tests for BFS reachability (5 tests)
│   ├── test_task2_dfs.py           # Tests for DFS reachability (5 tests)
│   ├── test_task3_bdd.py           # Tests for BDD reachability (6 tests)
│   ├── test_task4_deadlock.py      # Tests for deadlock detection (6 tests)
│   └── test_task5_optimization.py  # Tests for optimization (7 tests)
├── testcases/               # Test data (PNML files and expected outputs)
│   ├── all_task/            # Combined test cases
│   ├── task1/               # Task 1 test cases (test_1 to test_6)
│   ├── task2/               # Task 2 test cases
│   ├── task3/               # Task 3 test cases
│   ├── task4/               # Task 4 test cases
│   └── task5/               # Task 5 test cases
├── run.py                   # Main demonstration script
├── requirements.txt         # Python dependencies
└── README.md                # This documentation
```

## Module Documentation

Detailed documentation for each task can be found in [docs/tasks.md](docs/tasks.md).
---

## Examples

### Example 1: Simple Analysis

```python
from src.task1 import PetriNet
from src.task2 import BFS

# Load Petri Net
pn = PetriNet.from_pnml("testcases/all_task/test_1/example.pnml")

# Analyze reachability
bfs = BFS(pn)
reachable = bfs.compute_reachable()

# Print all reachable markings
for marking in reachable:
    print(marking)
```

### Example 2: Custom Optimization

```python
import numpy as np
from src.task1 import PetriNet
from src.task3 import BDD
from src.task5 import Optimization
from dd.autoref import BDD as BinaryDecisionDiagram

# Setup
pn = PetriNet.from_pnml("testcases/all_task/test_1/example.pnml")
manager = BinaryDecisionDiagram()
manager.declare(*pn.place_ids)

# Get reachable set
bdd_analyzer = BDD(pn, manager)
bdd_root, _ = bdd_analyzer.compute_reachable()

# Define custom objective (e.g., maximize tokens in important places)
c = np.zeros(len(pn.place_ids))
c[0] = 10  # High priority for first place
c[3] = -5  # Penalty for fourth place

# Optimize
optimizer = Optimization(manager)
best_marking, best_value = optimizer.maximize(pn.place_ids, bdd_root, c)
print(f"Best marking: {best_marking} with value: {best_value}")
```

## Technical Details

### 1-Safe Petri Nets

This framework is designed for **1-safe Petri Nets**, also known as **safe Petri Nets**, where:
- Each place can hold at most 1 token
- This ensures a finite state space
- Simplifies analysis and allows efficient algorithms

### Transition Firing Rule

A transition `t` is **enabled** at marking `M` if:
1. **Input Condition**: `M[p] >= I[t, p]` for all places `p` (enough tokens to consume)
2. **1-Safe Condition**: `M[p] - I[t, p] + O[t, p] <= 1` for all places `p` (result is 1-safe)

When an enabled transition fires:
- **New marking**: `M' = M - I[t, :] + O[t, :]`
- Tokens are removed from input places and added to output places

### Binary Decision Diagrams (BDDs)

BDDs provide a compact representation of Boolean functions:
- **Nodes**: Represent Boolean variables (places in the Petri Net)
- **Edges**: Represent variable assignments (0 or 1 token)
- **Advantages**: 
  - Canonical representation (unique for each function)
  - Efficient logical operations (AND, OR, NOT)
  - Can represent exponentially large sets in polynomial space

### Complexity Analysis

For a Petri Net with `n` places and `m` transitions:
- **State Space Size**: Up to `2^n` markings (in worst case)
- **BFS/DFS Time**: O(2^n × m) for explicit enumeration
- **BDD Space**: Often much smaller than `2^n` due to sharing of substructures
- **BDD Operations**: Polynomial in the size of the BDD (not the state space)

## License

This project is licensed under the MIT License.

## Development

### Project Dependencies

The project requires the following Python packages:

#### Core Libraries
- `numpy>=1.24`: Numerical computing for matrix operations
- `dd>=0.6.0`: **BDD library** - Binary Decision Diagrams for symbolic state space representation
- `pulp>=2.7.0`: **ILP library** - Integer Linear Programming solver (uses CBC backend) for deadlock detection
- `pytest>=7.0.0`: Testing framework

Install all dependencies:
```bash
pip install -r requirements.txt
```

### System Requirements

- Python 3.8 or higher
- 100MB free disk space
- 2GB RAM (for medium-sized Petri Nets)
