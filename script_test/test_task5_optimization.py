import numpy as np
from src.task5 import Optimization
from dd.autoref import BDD

def test_001():
    P = ["p1", "p2", "p3"]
    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.add_expr(r'(~ p1 /\ ~ p2 /\ p3) \/ (~ p1 /\ p2 /\ ~ p3) \/ (p1 /\ ~ p2 /\ ~ p3)')
    c = np.array([1, 2, 3])

    optimizer = Optimization(manager)
    marking, value = optimizer.maximize(P, expected_expr, c)  # type: ignore
    assert marking == [0,0,1]
    assert value == 3

def test_002():
    P = ["p1", "p2", "p3"]
    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.add_expr(r'(~ p1 /\ p2 /\ p3) \/ (p1 /\ ~ p2 /\ p3) \/ (p1 /\ p2 /\ ~ p3)')
    c = np.array([1, -2, 3])
    
    optimizer = Optimization(manager)
    marking, value = optimizer.maximize(P, expected_expr, c)  # type: ignore
    assert marking == [1,0,1]
    assert value == 4

def test_003():
    P = ["p1", "p2", "p3"]
    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.add_expr(r'(~ p1 /\ p2 /\ p3) \/ (p1 /\ ~ p2 /\ p3) \/ (p1 /\ p2 /\ ~ p3)')
    c = np.array([1, -2, -3])
    
    optimizer = Optimization(manager)
    marking, value = optimizer.maximize(P, expected_expr, c)  # type: ignore
    assert marking == [1,1,0]
    assert value == -1

def test_004():
    P = ["p1", "p2", "p3"]
    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.add_expr(r'(~ p1 /\ p2 /\ p3) \/ (p1 /\ ~ p2 /\ p3) \/ (p1 /\ p2 /\ ~ p3) \/ (p1 /\ p2 /\ p3)')
    c = np.array([5, 3, -2])
    
    optimizer = Optimization(manager)
    marking, value = optimizer.maximize(P, expected_expr, c)  # type: ignore
    assert marking == [1,1, 0]
    assert value == 8


def test_005():
    P = ["p1", "p2", "p3"]
    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.add_expr(r'(~ p1 /\ p2 /\ p3) \/ (~ p1 /\ p2 /\ ~ p3) \/ (p1 /\ p2 /\ ~ p3) \/ (p1 /\ p2 /\ p3)')
    c = np.array([1, -2, -2])
    
    optimizer = Optimization(manager)
    marking, value = optimizer.maximize(P, expected_expr, c)  # type: ignore
    assert marking == [1,1, 0]
    assert value == -1


def test_006():
    P = ["p1", "p2", "p3"]
    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.true
    c = np.array([1, -2, -2])
    
    optimizer = Optimization(manager)
    marking, value = optimizer.maximize(P, expected_expr, c)  # type: ignore
    assert marking == [1, 0, 0]
    assert value == 1

def test_007():
    P = ["p1", "p2", "p3"]
    manager = BDD()
    manager.declare(*P)
    expected_expr = manager.false
    c = np.array([1, -2, -2])
    
    optimizer = Optimization(manager)
    marking, value = optimizer.maximize(P, expected_expr, c)  # type: ignore
    assert marking == None
