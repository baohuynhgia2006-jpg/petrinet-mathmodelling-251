"""
Test script for Task 4: Deadlock Detection
Copy y nguyên từ .bin/TASK4
"""
# type: ignore
import numpy as np
from src.task1 import PetriNet
from src.task4 import Deadlock
from dd.autoref import BDD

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
    pn = PetriNet(P, T, P, T, I, O, M0) # type: ignore

    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.add_expr(r'(~ p1 /\ ~ p2 /\ p3) \/ (~ p1 /\ p2 /\ ~ p3) \/ (p1 /\ ~ p2 /\ ~ p3)')
    
    deadlock_analyzer = Deadlock(pn, manager)
    marking = deadlock_analyzer.find_deadlock_marking(expected_expr) #type: ignore

    assert marking == None

def test_002():
    P = ["p1", "p2", "p3"]
    T = ["t1", "t2", "t3"]
    I = np.array([[1,0,0],
                  [0,1,0],
                  [0,1,0]])
    O = np.array([[0,1,0],
                  [0,0,1],
                  [1,0,0]])
    M0 = np.array([1,0,0])
    pn = PetriNet(P, T, P, T, I, O, M0)  # type: ignore

    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.add_expr(r'(~ p1 /\ ~ p2 /\ p3) \/ (~ p1 /\ p2 /\ ~ p3) \/ (p1 /\ ~ p2 /\ ~ p3)')
    
    deadlock_analyzer = Deadlock(pn, manager)
    marking = deadlock_analyzer.find_deadlock_marking(expected_expr) #type: ignore

    assert marking == [0,0,1]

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

    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.add_expr(r'p1 /\ p2 /\ p3')
    
    deadlock_analyzer = Deadlock(pn, manager)
    marking = deadlock_analyzer.find_deadlock_marking(expected_expr)  # type: ignore

    assert marking == [1, 1, 1]


def test_004():
    P = ["p1", "p2", "p3"]
    T = ["t1", "t2", "t3"]
    I = np.array([[1,0,0],
                  [0,1,0],
                  [0,0,1]])
    O = np.array([[0,1,0],
                  [0,0,1],
                  [1,0,0]])
    M0 = np.array([1,0,1])
    pn = PetriNet(P, T, P, T, I, O, M0)  # type: ignore

    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.add_expr(r'(~ p1 /\ p2 /\ p3) \/ (p1 /\ p2 /\ ~ p3) \/ (p1 /\ ~ p2 /\ p3)')
    
    deadlock_analyzer = Deadlock(pn, manager)
    marking = deadlock_analyzer.find_deadlock_marking(expected_expr)  # type: ignore

    assert marking == None


def test_005():
    P = ["p1", "p2", "p3"]
    T = ["t1", "t2", "t3"]
    I = np.array([[1,0,0],
                  [0,1,0],
                  [0,0,1]])
    O = np.array([[0,1,0],
                  [0,0,1],
                  [1,0,0]])
    M0 = np.array([1,0,1])
    pn = PetriNet(P, T, P, T, I, O, M0)  # type: ignore

    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.add_expr(r'(~ p1 /\ p2 /\ p3) \/ (p1 /\ p2 /\ ~ p3) \/ (p1 /\ ~ p2 /\ p3)')
    
    deadlock_analyzer = Deadlock(pn, manager)
    marking = deadlock_analyzer.find_deadlock_marking(expected_expr)  # type: ignore

    assert marking == None

def test_006():
    P = ["p1", "p2"]
    T = ["t1"]
    I = np.array([[1, 0]])
    O = np.array([[1, 1]])
    M0 = np.array([1,0])
    pn = PetriNet(P, T, P, T, I, O, M0)  # type: ignore

    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.add_expr(r'p1')
    
    deadlock_analyzer = Deadlock(pn, manager)
    marking = deadlock_analyzer.find_deadlock_marking(expected_expr)    # type: ignore

    assert marking == [1, 1]
