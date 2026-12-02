"""
Task 2: Reachability Analysis using BFS and DFS
Implements breadth-first and depth-first search algorithms to compute reachable markings.
"""

from collections import deque
import numpy as np
from .task1 import PetriNet
from typing import Set, Tuple


class BFS:
    """
    Breadth-First Search for computing reachable markings in a Petri Net.
    """
    
    def __init__(self, petri_net: PetriNet):
        """
        Initialize BFS with a Petri Net.
        
        Args:
            petri_net: The Petri Net to analyze
        """
        self.pn = petri_net
        
    def compute_reachable(self) -> Set[Tuple[int, ...]]:
        """
        Compute all reachable markings using Breadth-First Search.
        
        Returns:
            Set of tuples representing all reachable markings
        """
        queue = deque([self.pn.M0])
        reachable = {tuple(self.pn.M0)}
        
        I = self.pn.I.T
        O = self.pn.O.T
        
        num_transitions = I.shape[1]
        
        while queue:
            current = queue.popleft()
            for t_idx in range(num_transitions):
                input_vec = I[:, t_idx]
                output_vec = O[:, t_idx]
                if np.all(current >= input_vec):
                    new_marking = current - input_vec + output_vec
                    if np.all(new_marking <= 1):
                        new_marking_tuple = tuple(new_marking)
                        if new_marking_tuple not in reachable:
                            reachable.add(new_marking_tuple)
                            queue.append(new_marking)
        
        return reachable


class DFS:
    """
    Depth-First Search for computing reachable markings in a Petri Net.
    """
    
    def __init__(self, petri_net: PetriNet):
        """
        Initialize DFS with a Petri Net.
        
        Args:
            petri_net: The Petri Net to analyze
        """
        self.pn = petri_net
        
    def compute_reachable(self) -> Set[Tuple[int, ...]]:
        """
        Compute all reachable markings using Depth-First Search.
        
        Returns:
            Set of tuples representing all reachable markings
        """
        stack = [self.pn.M0]
        reachable = {tuple(self.pn.M0)}
        I = self.pn.I.T
        O = self.pn.O.T
        num_transitions = I.shape[1]
        
        while stack:
            current = stack.pop()
            for t_idx in range(num_transitions):
                input_vec = I[:, t_idx]
                output_vec = O[:, t_idx]
                if np.all(current >= input_vec):
                    new_marking = current - input_vec + output_vec
                    if np.all(new_marking <= 1):
                        new_marking_tuple = tuple(new_marking)
                        if new_marking_tuple not in reachable:
                            reachable.add(new_marking_tuple)
                            stack.append(new_marking)
        
        return reachable
