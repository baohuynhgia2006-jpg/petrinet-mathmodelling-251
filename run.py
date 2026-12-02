#!/usr/bin/env python3
"""
Petri Net Analysis Runner

This script performs comprehensive analysis on Petri Nets including:
- Explicit reachability (BFS/DFS)
- Symbolic reachability (BDD)
- Deadlock detection
- Optimization over markings

Usage: python run.py [--pnml PNML_FILE] [--expected EXPECTED_FILE]
"""

import argparse
import time
from pathlib import Path
import pprint

import numpy as np
from dd.autoref import BDD as BinaryDecisionDiagram
from sympy import symbols, SOPform

from src.task1 import PetriNet
from src.task2 import BFS, DFS
from src.task3 import BDD
from src.task4 import Deadlock
from src.task5 import Optimization, OptimizationILP


def load_petri_net(pnml_path: str) -> PetriNet:
    """Load Petri Net from PNML file."""
    pn = PetriNet.from_pnml(pnml_path)
    print("\n" + "="*60)
    print("PETRI NET LOADING")
    print("="*60)
    print("\nPetri Net Details:")
    print(pn)
    return pn


def analyze_reachability_explicit(pn: PetriNet, method: str) -> tuple:
    """Perform explicit reachability analysis using BFS or DFS."""
    analyzer_class = BFS if method.upper() == 'BFS' else DFS
    analyzer = analyzer_class(pn)

    start = time.perf_counter()
    reachable = analyzer.compute_reachable()
    elapsed = time.perf_counter() - start

    print("\n" + "="*60)
    print(f"EXPLICIT REACHABILITY ANALYSIS - {method}")
    print("="*60)
    print(f"\n{method} Reachable Markings:")
    for marking in sorted(reachable):
        print(np.array(marking))
    return reachable, elapsed


def analyze_reachability_symbolic(pn: PetriNet, bdd_manager) -> tuple:
    """Perform symbolic reachability analysis using BDD."""
    analyzer = BDD(pn, bdd_manager)

    start = time.perf_counter()
    bdd_root, count = analyzer.compute_reachable(report_time=False)
    elapsed = time.perf_counter() - start

    print("\n" + "="*60)
    print("SYMBOLIC REACHABILITY ANALYSIS - BDD")
    print("="*60)
    print(f"\nBDD Reachable Markings: {count}")
    print("Satisfying assignments:")
    assignments = list(bdd_manager.pick_iter(bdd_root))
    print("--- BDD Reachable ---")
    print("Satisfying all:", assignments)
    
    # Minimize DNF
    if assignments:
        place_ids = pn.place_ids
        sym_vars = symbols(place_ids)
        minterms = []
        for assignment in assignments:
            binary = ''.join('1' if assignment[var] else '0' for var in place_ids)
            minterms.append(int(binary, 2))
        minimized_expr = SOPform(sym_vars, minterms)
        # Format as Or(And(...), ...)
        terms = []
        for and_term in minimized_expr.args:
            literals = []
            for lit in and_term.args:
                literals.append(str(lit))
            terms.append(f"And({', '.join(literals)})")
        minimized_str = f"(Or({', '.join(terms)}),)"
        print("Minimized =", minimized_str)
    else:
        print("No reachable markings.")
    
    print(f"BDD reachable markings = {count}")
    
    return bdd_root, count, elapsed


def detect_deadlocks(pn: PetriNet, bdd_manager, bdd_root) -> None:
    """Detect deadlocks in the Petri Net."""
    detector = Deadlock(pn, bdd_manager)
    deadlock = detector.find_deadlock_marking(bdd_root)

    print("\n" + "="*60)
    print("DEADLOCK DETECTION")
    print("="*60)
    if deadlock:
        print(f"\nDeadlock Marking found:")
        print(deadlock)
    else:
        print("\nNo deadlock reachable.")


def optimize_markings(bdd_manager, place_ids, bdd_root, coefficients) -> None:
    """Perform optimization over reachable markings."""
    print("\n" + "="*60)
    print("OPTIMIZATION OVER REACHABLE MARKINGS")
    print("="*60)
    optimizer = Optimization(bdd_manager)
    optimal_marking, optimal_value = optimizer.maximize(place_ids, bdd_root, coefficients)
    print(f"\nOptimization Results:")
    print(f"Objective: maximize c^T · M with c = {coefficients}")
    print(f"Optimal Marking: {optimal_marking}")
    print(f"Optimal Value: {optimal_value}")

def optimize_markings_ILP(petri_net, coefficients, maximize) -> None:
    """Perform optimization over reachable markings."""
    print("\n" + "="*60)
    print("OPTIMIZATION OVER REACHABLE MARKINGS")
    print("="*60)
    optimizer = OptimizationILP(petri_net)
    optimal_marking, optimal_value = optimizer.optimize(coefficients, maximize)
    print(f"\nOptimization Results:")
    print(f"Objective: maximize c^T · M with c = {coefficients}")
    print(f"Optimal Marking: {optimal_marking}")
    print(f"Optimal Value: {optimal_value}")


def main():
    parser = argparse.ArgumentParser(description="Petri Net Analysis Tool")
    parser.add_argument('pnml', nargs='?', default="testcases/task1/test_5/example.pnml",
                        help="Path to PNML file")
    parser.add_argument('--expected', default="testcases/task1/test_5/expected.txt",
                        help="Path to expected results file")
    args = parser.parse_args()

    # Load Petri Net
    pn = load_petri_net(args.pnml)

    # Initialize BDD manager
    bdd_manager = BinaryDecisionDiagram()
    bdd_manager.declare(*pn.place_ids)

    # # Explicit Reachability Analysis
    bfs_reachable, bfs_time = analyze_reachability_explicit(pn, 'BFS')
    dfs_reachable, dfs_time = analyze_reachability_explicit(pn, 'DFS')

    # Symbolic Reachability Analysis
    bdd_root, bdd_count, bdd_time = analyze_reachability_symbolic(pn, bdd_manager)

    # Performance Summary
    print("\n" + "="*60)
    print("PERFORMANCE COMPARISON")
    print("="*60)
    print("\nPerformance Comparison:")
    print(f"BFS time: {bfs_time:.6f}s")
    print(f"DFS time: {dfs_time:.6f}s")
    print(f"BDD time: {bdd_time:.6f}s")
    if bdd_time > 0:
        speedup = bfs_time / bdd_time
        print(f"Speedup (BFS vs BDD): {speedup:.2f}x")

    # Deadlock Detection
    detect_deadlocks(pn, bdd_manager, bdd_root)

    # Optimization
    coefficients = [1] * len(pn.place_ids)
    optimize_markings(bdd_manager, pn.place_ids, bdd_root, coefficients) # Explicit enumeration
    optimize_markings_ILP(pn,coefficients,True) # ILP method
    


if __name__ == "__main__":
    main()
