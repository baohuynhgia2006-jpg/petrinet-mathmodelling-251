## Module Documentation

This document provides detailed technical documentation for the Petri Net analysis framework implementation. It describes the classes, methods, and algorithms used in each task module. The documentation reflects the current codebase and includes implementation details, usage examples, and rationale for design decisions.

### Task 1: Petri Net Representation

**Module**: `src/task1.py`  
**Class**: `PetriNet`

This module provides the core data structure for representing and parsing Petri Nets from PNML files. It implements a parser that extracts places, transitions, arcs, and initial markings from XML-based PNML format, then represents the net using matrices for efficient computation.

#### Key Features:
- **PNML Parser**: Loads Petri Nets from XML-based PNML files using Python's `xml.etree.ElementTree`
- **Matrix Representation**: Uses input matrix `I` and output matrix `O` to represent arc relations, enabling fast transition firing checks
- **Initial Marking**: Stores the initial state of the Petri Net as a vector
- **Consistency Verification**: Checks that all arcs connect valid places and transitions

#### Why This Implementation?
- **Matrices for Efficiency**: Using NumPy arrays for I and O allows vectorized operations (e.g., `M >= I[t,:]`), which is faster than looping through individual arcs.
- **XML Parsing**: PNML is a standard format; using ElementTree is lightweight and built-in, avoiding external dependencies.
- **1-Safe Focus**: The framework assumes 1-safe nets (each place holds ≤1 token), simplifying state space to 2^n markings.

#### Class: `PetriNet`

**Attributes:**
- `place_ids`: List of unique place identifiers (from PNML) - used as keys for matrices and markings
- `trans_ids`: List of unique transition identifiers (from PNML)
- `place_names`: List of human-readable place names (optional, for display)
- `trans_names`: List of human-readable transition names (optional, for display)
- `I`: Input matrix (transitions × places) - `I[t,p] = 1` if arc from place p to transition t
- `O`: Output matrix (transitions × places) - `O[t,p] = 1` if arc from transition t to place p
- `M0`: Initial marking vector (tokens per place at start)

**Methods:**

```python
@classmethod
def from_pnml(cls, filename: str) -> "PetriNet"
```
Loads a Petri Net from a PNML file by parsing XML, extracting components, building matrices, and verifying consistency.

**Parameters:**
- `filename`: Path to the PNML file (string)

**Returns:**
- A `PetriNet` instance with all attributes populated

**Implementation Details:**
1. Parse XML root using `ET.parse(filename)`
2. Extract places: IDs, names, initial markings (default 0 if missing)
3. Extract transitions: IDs, names
4. Build index mappings for fast matrix access
5. Process arcs: For each arc, determine if input (place→transition) or output (transition→place), set matrix values
6. Construct M0 vector from initial markings
7. Verify consistency: Ensure all arc endpoints exist and connect place↔transition only
8. Return instance

```python
def __str__(self) -> str
```
Returns a string representation of the Petri Net, including places, transitions, matrices, and initial marking.

**Returns:**
- Formatted string with all Petri Net components

```python
@staticmethod
def _verify_consistency(place_ids: List[str], trans_ids: List[str], arcs) -> None
```
Verifies the consistency of the Petri Net structure.

**Parameters:**
- `place_ids`: List of place identifiers
- `trans_ids`: List of transition identifiers
- `arcs`: List of arc elements from PNML

**Raises:**
- `ValueError`: If arcs reference non-existent nodes or connect invalid node types

**Why This Way?** Parsing step-by-step ensures robustness; matrices enable O(1) firing checks per transition; verification prevents invalid nets.

**Example:**
```python
from src.task1 import PetriNet

pn = PetriNet.from_pnml("testcases/all_task/test_1/example.pnml")
print(pn)  # Displays structure: places, transitions, matrices, M0
```

**Additional Examples:**
- **Loading and Inspecting a PNML File:**
  ```python
  pn = PetriNet.from_pnml("testcases/task1/test_1/example.pnml")
  print(f"Places: {len(pn.place_ids)}, Transitions: {len(pn.trans_ids)}")
  print(f"Initial marking: {pn.M0}")
  ```
  Output: Places: 3, Transitions: 2, Initial marking: [1 0 0]

- **Accessing Matrix Elements:**
  ```python
  print("Transition 0 input places:", pn.I[0, :])  # Which places feed transition 0
  print("Transition 0 output places:", pn.O[0, :])  # Which places receive from transition 0
  ```
  Output: Transition 0 input places: [1 0 0], Transition 0 output places: [0 1 0]

### Task 2: Graph-based Reachability

**Module**: `src/task2.py`  
**Classes**: `BFS`, `DFS`

This module implements explicit state space exploration using breadth-first and depth-first search algorithms to compute all reachable markings from the initial marking.

#### Why This Implementation?
- **Explicit Enumeration**: Suitable for small nets; BFS ensures shortest-path order, DFS uses less memory for deep searches.
- **Queue/Stack**: Standard data structures (deque for BFS efficiency, list for DFS simplicity).
- **Set for Visited**: Prevents revisiting states, avoiding infinite loops in cyclic nets.
- **1-Safe Check**: Ensures only valid markings are added, as nets are bounded.

#### Class: `BFS` (Breadth-First Search)

Computes all reachable markings by exploring level-by-level (same number of firings).

**Methods:**

```python
def __init__(self, petri_net: PetriNet)
```
Initialize with a Petri Net instance. Stores reference for access to matrices and M0.

```python
def compute_reachable(self) -> Set[Tuple[int, ...]]
```
Computes all reachable markings using BFS.

**Returns:**
- Set of tuples, each tuple is a marking (e.g., (1,0,1) for 3 places)

**Implementation Details:**
1. Initialize queue with M0, visited set with M0
2. Transpose matrices I and O for efficient vector operations (I.T becomes places × transitions)
3. While queue not empty: Dequeue current marking
4. For each transition: Check if enabled (M >= I.T[:,t]) and new marking <=1
5. If new marking not visited: Add to visited and queue
6. Return visited set

**Why BFS?** Explores breadth-first for completeness; finds all states at depth k before k+1; good for finding minimal firing sequences.

**Example:**
```python
from src.task1 import PetriNet
from src.task2 import BFS

pn = PetriNet.from_pnml("testcases/all_task/test_1/example.pnml")
bfs_analyzer = BFS(pn)
reachable = bfs_analyzer.compute_reachable()  # Set of tuples
print(f"Found {len(reachable)} reachable markings")
```

**Additional Examples:**
- **Comparing BFS and DFS:**
  ```python
  from src.task2 import DFS

  bfs_reach = bfs_analyzer.compute_reachable()
  dfs_analyzer = DFS(pn)
  dfs_reach = dfs_analyzer.compute_reachable()
  print(f"BFS reachable: {sorted(bfs_reach)}")
  print(f"DFS reachable: {sorted(dfs_reach)}")
  print(f"Same set? {bfs_reach == dfs_reach}")
  ```
  Output: BFS reachable: [(0, 0, 1), (0, 1, 0), (1, 0, 0)], DFS reachable: [(0, 0, 1), (0, 1, 0), (1, 0, 0)], Same set? True

- **Manual Transition Firing Check:**
  ```python
  import numpy as np
  marking = np.array([1, 0, 0])
  t_idx = 0
  if np.all(marking >= pn.I[t_idx, :]):
      new_marking = marking - pn.I[t_idx, :] + pn.O[t_idx, :]
      if np.all(new_marking <= 1):
          print(f"Transition {t_idx} fires to: {new_marking}")
  ```
  Output: Transition 0 fires to: [0 1 0]

### Task 3: Symbolic Reachability with BDDs

**Module**: `src/task3.py`  
**Class**: `BDD`

This module uses Binary Decision Diagrams (BDDs) for symbolic state space representation, computing reachable markings without enumerating them explicitly.

#### Why This Implementation?
- **Symbolic Computation**: BDDs represent sets of states compactly; operations like AND/OR are efficient.
- **Iterative Image Computation**: Computes fixed point by repeatedly applying transition relation.
- **Primed Variables**: Use x' for next states to model transitions as relations.
- **Scalability**: Better than explicit for large state spaces (up to 2^n states symbolically).

#### Class: `BDD`

**Methods:**

```python
def __init__(self, petri_net: PetriNet, manager: BinaryDecisionDiagram)
```
Initialize with Petri Net and BDD manager. Sets up primed variables for transitions.

**Parameters:**
- `petri_net`: The Petri Net
- `manager`: `dd.autoref.BDD` instance for operations

```python
def compute_reachable(self, report_time: bool = False) -> Tuple
```
Computes reachable markings symbolically.

**Returns:**
- `(bdd_node, count)` or `(bdd_node, count, time)` - BDD root and number of states

**Implementation Details:**
1. Start with R = BDD of M0
2. Compute global T = OR of all transition relations T_t (built via _build_transition_bdd)
3. While true: Compute image (existential over current vars), add new states to R
4. Stop when no new states
5. Count states in BDD

**Why BDD?** Canonical, efficient for Boolean operations; avoids exponential enumeration.

**Methods:**

```python
def _build_transition_bdd(self, t_idx: int) -> BinaryDecisionDiagram
```
Builds the BDD for a single transition's firing relation.

**Parameters:**
- `t_idx`: Index of the transition

**Returns:**
- BDD node representing the transition relation (enable ∧ effect)

**Implementation Details:**
- **Enable part**: AND over input places (must have tokens) and output places (must be empty for 1-safe)
- **Effect part**: Next marking based on consumed/produced tokens, unchanged places use IFF logic

**Example:**
```python
from dd.autoref import BDD as BinaryDecisionDiagram
from src.task3 import BDD

manager = BinaryDecisionDiagram()
manager.declare(*pn.place_ids)

bdd_analyzer = BDD(pn, manager)
bdd_root, count = bdd_analyzer.compute_reachable()
print(f"BDD has {count} states")
```

**Additional Examples:**
- **BDD with Time Reporting:**
  ```python
  bdd_root, count, time_taken = bdd_analyzer.compute_reachable(report_time=True)
  print(f"States: {count}, Time: {time_taken:.4f}s")
  ```
  Output: States: 4, Time: 0.0012s

- **Inspecting BDD Expression:**
  ```python
  expr = manager.to_expr(bdd_root)
  print(f"BDD expression: {expr}")
  ```
  Output: BDD expression: (p1 & ~p2 & ~p3) | (~p1 & p2 & ~p3) | (~p1 & ~p2 & p3) | (p1 & p2 & p3)

### Task 4: Deadlock Detection

**Module**: `src/task4.py`  
**Class**: `Deadlock`

This module detects deadlocks (markings with no enabled transitions) using ILP combined with BDD reachability.

#### Why This Implementation?
- **ILP for Deadlock Check**: Formulates as optimization problem; maximize enabled transitions (0 if deadlock).
- **BDD Integration**: Checks only reachable states, not all possible.
- **PuLP Solver**: Uses CBC for integer programming; efficient for small problems.

#### Class: `Deadlock`

**Methods:**

```python
def __init__(self, petri_net: PetriNet, manager: BinaryDecisionDiagram)
```
Initialize with Petri Net and BDD manager.

```python
def find_deadlock_marking(self, bdd: int) -> Optional[List[int]]
```
Finds one deadlock marking in reachable set.

**Parameters:**
- `bdd`: BDD of reachable states

**Returns:**
- Deadlock marking (list) or None

**Implementation Details:**
1. For each reachable marking from BDD:
2. Use ILP: Variables y[t] (1 if enabled), maximize sum y[t]
3. Constraints: Enablement (M >= I if y=1), 1-safe
4. If max y=0, it's deadlock

```python
def find_all_deadlock_markings(self, bdd: int, max_tokens_only: bool = False) -> List[List[int]]
```
Finds all deadlock markings in reachable set.

**Parameters:**
- `bdd`: BDD of reachable states
- `max_tokens_only`: If True, return only deadlocks with maximum token count

**Returns:**
- List of deadlock markings

```python
def _is_dead_marking_ilp(self, marking: List[int]) -> bool
```
Checks if a marking is dead using ILP.

**ILP Formulation:**
- Variables: y[t] ∈ {0,1} (1 if transition t enabled)
- Objective: maximize Σ y[t]
- Constraints: For each t, if y[t]=1 then M >= I[t,:] and M - I[t,:] + O[t,:] <= 1
- If optimal = 0, deadlock

**Returns:**
- True if deadlock

**Example:**
```python
from src.task4 import Deadlock

deadlock_detector = Deadlock(pn, manager)
deadlock = deadlock_detector.find_deadlock_marking(bdd_root)
if deadlock: print(f"Deadlock: {deadlock}")
```

**Additional Examples:**
- **Checking Specific Marking for Deadlock:**
  ```python
  test_marking = [0, 0, 1]  # Example marking
  is_dead = deadlock_detector._is_dead_marking_ilp(test_marking)
  print(f"Marking {test_marking} is deadlock: {is_dead}")
  ```
  Output: Marking [0, 0, 1] is deadlock: True

- **Full Deadlock Search with Time:**
  ```python
  import time
  start = time.time()
  dl = deadlock_detector.find_deadlock_marking(bdd_root)
  elapsed = time.time() - start
  print(f"Deadlock found: {dl}, Time: {elapsed:.4f}s")
  ```
  Output: Deadlock found: [0, 0, 1], Time: 0.0234s

### Task 5: Marking Optimization

**Module**: `src/task5.py`  
**Class**: `Optimization`

This module optimizes linear objectives over reachable markings using BDD-based max/min.

#### Why This Implementation?
- **BDD for Optimization**: Symbolic search for best marking without enumeration.
- **Linear Objective**: c · M; BDD supports weighted max/min.
- **Efficiency**: Avoids checking all states explicitly.

#### Class: `Optimization`

**Methods:**

```python
def __init__(self, manager: BinaryDecisionDiagram)
```
Initialize with BDD manager.

```python
def maximize(self, place_ids: List[str], bdd: int, c: np.ndarray) -> Tuple[Optional[List[int]], Optional[int]]
```
Finds marking maximizing c · M in reachable set using explicit enumeration over BDD states.

**Parameters:**
- `place_ids`: Place order for c alignment
- `bdd`: Reachable BDD
- `c`: Coefficient vector

**Returns:**
- (best_marking, best_value) or (None, None)

**Implementation Details:**
1. Extract all reachable markings from BDD
2. Enumerate and compute objective for each
3. Return optimal marking and value

#### Class: `OptimizationILP`

Uses Integer Linear Programming to optimize over the state space without explicit enumeration.

**Methods:**

```python
def __init__(self, petri_net: PetriNet)
```
Initialize with Petri Net.

```python
def optimize(self, objective_coeffs: List, maximize: bool) -> Tuple[Optional[List[int]], Optional[int]]
```
Optimizes linear objective over reachable markings using ILP with bounded firing sequences.

**Parameters:**
- `objective_coeffs`: Coefficients for objective function
- `maximize`: Whether to maximize or minimize

**Returns:**
- (optimal_marking, optimal_value) or (None, None)

**Implementation Details:**
- Uses bounded Parikh vectors (up to k=5 transitions)
- Formulates ILP with marking equations and transition constraints
- Compares with initial marking as baseline

**Example:**
```python
import numpy as np
from src.task5 import Optimization

c = np.array([1, -1, 2])  # Weights for places
optimizer = Optimization(manager)
best_m, best_v = optimizer.maximize(pn.place_ids, bdd_root, c)
print(f"Best: {best_m}, Value: {best_v}")
```

**Additional Examples:**
- **Minimizing Objective:**
  ```python
  # Assuming minimize method exists or use negative weights
  min_m, min_v = optimizer.maximize(pn.place_ids, bdd_root, -c)  # Minimize by maximizing negative
  print(f"Worst: {min_m}, Value: {min_v}")
  ```
  Output: Worst: [0, 1, 0], Value: -1

- **Custom Weights Example:**
  ```python
  weights = np.array([10, -5, 0])  # High reward for place 0, penalty for place 1
  opt_m, opt_v = optimizer.maximize(pn.place_ids, bdd_root, weights)
  print(f"Optimal with custom weights: {opt_m} -> {opt_v}")
  ```
  Output: Optimal with custom weights: [1, 0, 0] -> 10