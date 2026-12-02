"""
Test script for Task 3: BDD-based Symbolic Reachability
Copy y nguyên từ .bin/TASK3
"""
# type: ignore
import numpy as np
from src.task1 import PetriNet
from src.task3 import BDD
from dd.autoref import BDD as BinaryDecisionDiagram


def test_001():
    P = ["p1", "p2", "p3"]
    T = ["t1", "t2", "t3"]
    I = np.array([[1,0,0],
                  [0,1,0],
                  [0,0,1]])
    O = np.array([[0,1,0],
                  [0,0,1],
                  [1,0,0]])
    M0 = np.array([1,0,0])
    
    pn = PetriNet(P, T, P, T, I, O, M0)  # type: ignore
    manager = BinaryDecisionDiagram()
    manager.declare(*P)
    
    bdd_analyzer = BDD(pn, manager)
    bdd, count = bdd_analyzer.compute_reachable()

    expected_bdd = manager.add_expr(r'(~ p1 /\ ~ p2 /\ p3) \/ (~ p1 /\ p2 /\ ~ p3) \/ (p1 /\ ~ p2 /\ ~ p3)')  # type: ignore

    assert count == 3
    assert bdd == expected_bdd  # type: ignore 


def test_002():
    P = ["p1", "p2", "p3"]
    T = ["t1", "t2", "t3"]
    I = np.array([[1,0,0],
                  [0,1,0],
                  [0,0,1]])
    O = np.array([[0,1,0],
                  [0,0,1],
                  [1,0,0]])
    M0 = np.array([1,0,1])
    
    pn = PetriNet(P, T, P, T, I, O, M0) # type: ignore
    manager = BinaryDecisionDiagram()
    manager.declare(*P)
    
    bdd_analyzer = BDD(pn, manager)
    bdd, count = bdd_analyzer.compute_reachable()

    expected_bdd = manager.add_expr(r'(~ p1 /\ p2 /\ p3) \/ (p1 /\ p2 /\ ~ p3) \/ (p1 /\ ~ p2 /\ p3)')

    assert count == 3
    assert bdd == expected_bdd 


def test_003():
    P = ["p1", "p2", "p3"]
    T = ["t1", "t2", "t3"]
    I = np.array([[1,0,0],
                  [0,1,0],
                  [0,0,1]])
    O = np.array([[0,1,0],
                  [0,0,1],
                  [1,0,0]])
    M0 = np.array([1,1,1])
    
    pn = PetriNet(P, T, P, T, I, O, M0)  # type: ignore
    manager = BinaryDecisionDiagram()
    manager.declare(*P)
    
    bdd_analyzer = BDD(pn, manager)
    bdd, count = bdd_analyzer.compute_reachable()

    expected_bdd = manager.add_expr(r'p1 /\ p2 /\ p3')

    assert count == 1
    assert bdd == expected_bdd 


def test_004():
    P = ['P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7']
    T = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8']
    I = np.array([[1, 0, 0, 0, 0, 0, 0],
                [0, 0, 0, 1, 0, 1, 0],
                [0, 1, 0, 0, 0, 0, 0],
                [0, 0, 1, 0, 0, 0, 0],
                [0, 0, 0, 0, 1, 0, 0],
                [0, 0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0, 0]])
    O = np.array([[0, 1, 0, 0, 1, 0, 0],
                [0, 0, 0, 0, 0, 0, 1],
                [0, 0, 1, 0, 0, 0, 0],
                [0, 0, 0, 1, 0, 0, 0],
                [0, 0, 0, 0, 0, 1, 0],
                [0, 0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0, 0]])
    M0 = np.array([1, 0, 0, 0, 0, 0, 0])
    
    pn = PetriNet(P, T, P, T, I, O, M0) # type: ignore
    manager = BinaryDecisionDiagram()
    manager.declare(*P)
    
    bdd_analyzer = BDD(pn, manager)
    bdd, count = bdd_analyzer.compute_reachable()

    expected_bdd = manager.add_expr(r'(~ P1 /\ ~ P2 /\ ~ P3 /\ ~ P4 /\ ~ P5 /\ ~ P6 /\ P7) \/ (~ P1 /\ ~ P2 /\ ~ P3 /\ P4 /\ ~ P5 /\ P6 /\ ~ P7) \/ (~ P1 /\ ~ P2 /\ ~ P3 /\ P4 /\ P5 /\ ~ P6 /\ ~ P7) \/ (~ P1 /\ ~ P2 /\ P3 /\ ~ P4 /\ ~ P5 /\ P6 /\ ~ P7) \/ (~ P1 /\ ~ P2 /\ P3 /\ ~ P4 /\ P5 /\ ~ P6 /\ ~ P7) \/ (~ P1 /\ P2 /\ ~ P3 /\ ~ P4 /\ ~ P5 /\ P6 /\ ~ P7) \/ (~ P1 /\ P2 /\ ~ P3 /\ ~ P4 /\ P5 /\ ~ P6 /\ ~ P7) \/ (P1 /\ ~ P2 /\ ~ P3 /\ ~ P4 /\ ~ P5 /\ ~ P6 /\ ~ P7)')
    
    assert count == 8
    assert bdd == expected_bdd 


def test_005():
    P = ['P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7']
    T = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8']
    I = np.array([[1, 0, 0, 0, 0, 0, 0],
                [0, 0, 0, 1, 0, 1, 0],
                [0, 1, 0, 0, 0, 0, 0],
                [0, 0, 1, 0, 0, 0, 0],
                [0, 0, 0, 0, 1, 0, 0],
                [0, 0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0, 0]])
    O = np.array([[0, 1, 0, 0, 1, 0, 0],
                [0, 0, 0, 0, 0, 0, 1],
                [0, 0, 1, 0, 0, 0, 0],
                [0, 0, 0, 1, 0, 0, 0],
                [0, 0, 0, 0, 0, 1, 0],
                [0, 0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0, 0],
                [0, 0, 0, 0, 0, 0, 0]])
    M0 = np.array([1, 0, 0, 0, 0, 1, 0])
    
    pn = PetriNet(P, T, P, T, I, O, M0)  # type: ignore
    manager = BinaryDecisionDiagram()
    manager.declare(*P)
    
    bdd_analyzer = BDD(pn, manager)
    bdd, count = bdd_analyzer.compute_reachable()

    expected_bdd = manager.add_expr(r'(~ P1 /\ ~ P2 /\ ~ P3 /\ ~ P4 /\ ~ P5 /\ P6 /\ P7) \/ (~ P1 /\ ~ P2 /\ ~ P3 /\ ~ P4 /\ P5 /\ ~ P6 /\ P7) \/ (~ P1 /\ ~ P2 /\ ~ P3 /\ P4 /\ P5 /\ P6 /\ ~ P7) \/ (~ P1 /\ ~ P2 /\ P3 /\ ~ P4 /\ P5 /\ P6 /\ ~ P7) \/ (~ P1 /\ P2 /\ ~ P3 /\ ~ P4 /\ P5 /\ P6 /\ ~ P7) \/ (P1 /\ ~ P2 /\ ~ P3 /\ ~ P4 /\ ~ P5 /\ P6 /\ ~ P7)')
        
    assert count == 6
    assert bdd == expected_bdd 


def test_007():
    P = ['P1', 'P2', 'P3', 'P4', 'P5']
    T = ['T1', 'T2', 'T3', 'T4']
    I = np.array([
        [1, 0, 0, 0, 0],
        [0, 1, 0, 0, 0],
        [0, 0, 0, 1, 1],
        [0, 0, 1, 0, 0]
    ])
    O = np.array([
        [0, 1, 1, 1, 0],
        [1, 0, 0, 0, 0],
        [1, 0, 0, 0, 0],
        [0, 0, 0, 0, 1]
    ])
    M0 = np.array([1, 0, 0, 0, 0])
    
    pn = PetriNet(P, T, P, T, I, O, M0)  # type: ignore
    manager = BinaryDecisionDiagram()
    manager.declare(*P)
    
    bdd_analyzer = BDD(pn, manager)
    bdd, count = bdd_analyzer.compute_reachable()

    expected_bdd = manager.add_expr(r'(~ P1 /\ P2 /\ ~ P3 /\ P4 /\ P5) \/ (~ P1 /\ P2 /\ P3 /\ P4 /\ ~ P5) \/ (P1 /\ ~ P2 /\ ~ P3 /\ ~ P4 /\ ~ P5) \/ (P1 /\ ~ P2 /\ ~ P3 /\ P4 /\ P5) \/ (P1 /\ ~ P2 /\ P3 /\ P4 /\ ~ P5) \/ (P1 /\ P2 /\ ~ P3 /\ ~ P4 /\ ~ P5)')

    assert count == 6
    assert bdd == expected_bdd 
