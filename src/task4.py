"""
Task 4: Deadlock Detection
Identifies deadlock states (markings where no transition can fire) in reachable markings.
Combines ILP formulation with BDD-based reachability analysis.

Libraries used:
- dd (Decision Diagrams): For BDD-based symbolic state space representation
- PuLP: For ILP (Integer Linear Programming) solver to check deadlock conditions
"""

from typing import List, Optional
from dd.autoref import BDD as BinaryDecisionDiagram
from .task1 import PetriNet
import numpy as np
import time
import pulp


class Deadlock:
    """
    Deadlock detection for Petri Nets using ILP formulation combined with BDD.
    A deadlock is a dead marking (no enabled transitions) that is reachable.
    """
    
    def __init__(self, petri_net: PetriNet, manager: BinaryDecisionDiagram):
        """
        Initialize deadlock detector with a Petri Net and BDD manager.
        
        Args:
            petri_net: The Petri Net to analyze
            manager: BDD manager for symbolic operations
        """
        self.pn = petri_net
        self.manager = manager
        
    def find_deadlock_marking(self, bdd: int) -> Optional[List[int]]:
        """
        Find a reachable marking that is a deadlock state.
        Uses ILP formulation to check if a marking is dead, combined with BDD reachable set.
        
        Args:
            bdd: BDD node representing the reachable state space
            
        Returns:
            A deadlock marking if found, None otherwise
        """
        start_time = time.time()
        count = 0
        for point in self.manager.pick_iter(bdd, care_vars=set(self.pn.place_ids)):  # type: ignore
            marking = [int(point.get(pid, 0)) for pid in self.pn.place_ids]
            
            if self._is_dead_marking_ilp(marking):
                elapsed_time = time.time() - start_time
                print(f"Deadlock detection time: {elapsed_time:.6f} seconds")
                return marking
            count += 1
        
        elapsed_time = time.time() - start_time
        print(f"Deadlock detection time: {elapsed_time:.6f} seconds")
        return None
    
    def find_all_deadlock_markings(self, bdd: int, max_tokens_only: bool = False) -> List[List[int]]:
        """
        Find all reachable markings that are deadlock states.
        Uses ILP formulation to check if a marking is dead, combined with BDD reachable set.
        
        Args:
            bdd: BDD node representing the reachable state space
            max_tokens_only: If True, only return deadlocks with maximum number of tokens
            
        Returns:
            List of all deadlock markings found
        """
        start_time = time.time()
        deadlocks = []
        max_iterations = 1000  # Limit to avoid timeout
        count = 0
        
        for point in self.manager.pick_iter(bdd, care_vars=set(self.pn.place_ids)):  # type: ignore
            if count >= max_iterations:
                break
            marking = [int(point.get(pid, 0)) for pid in self.pn.place_ids]
            
            if self._is_dead_marking_ilp(marking):
                deadlocks.append(marking)
            count += 1
        
        # Filter to only markings with maximum tokens if requested
        if max_tokens_only and deadlocks:
            max_tokens = max(sum(m) for m in deadlocks)
            deadlocks = [m for m in deadlocks if sum(m) == max_tokens]
        
        elapsed_time = time.time() - start_time
        print(f"Deadlock detection time: {elapsed_time:.6f} seconds")
        
        return deadlocks
    
    def _is_dead_marking_ilp(self, marking: List[int]) -> bool:
        """
        Check if a marking is dead using ILP formulation.
        
        ILP Formulation for Deadlock Detection:
        ========================================
        For a marking M to be NOT dead, there must exist at least one transition t that is enabled.
        
        We formulate this as an ILP problem:
        
        Variables:
            - y[t] ∈ {0,1} for each transition t (1 if transition t is enabled, 0 otherwise)
        
        Objective:
            maximize Σ y[t]  (find at least one enabled transition)
        
        Constraints (for each transition t):
            1. Enablement: M[p] >= I[t,p] × y[t] for all places p
            2. 1-safe: M[p] - I[t,p] + O[t,p] <= 1 (when y[t]=1)
        
        If optimal objective value > 0, then at least one transition is enabled → NOT deadlock
        If optimal objective value = 0, then no transition is enabled → DEADLOCK
        
        Args:
            marking: The marking to check
            
        Returns:
            True if marking is dead (no transition enabled), False otherwise
        """
        prob = pulp.LpProblem("Deadlock_Detection", pulp.LpMaximize)
        y = {}
        for t_idx, trans_id in enumerate(self.pn.trans_ids):
            y[t_idx] = pulp.LpVariable(f"y_{trans_id}", cat='Binary')
        prob += pulp.lpSum([y[t_idx] for t_idx in range(len(self.pn.trans_ids))])
        
        marking_array = np.array(marking)
        for t_idx in range(len(self.pn.trans_ids)):
            for p_idx in range(len(self.pn.place_ids)):
                # Constraint 1: If y[t]=1, then M[p] >= I[t,p]
                # Rewrite as: M[p] >= I[t,p] * y[t]
                if self.pn.I[t_idx, p_idx] > 0:
                    prob += marking_array[p_idx] >= self.pn.I[t_idx, p_idx] * y[t_idx]
                
                # Constraint 2: 1-safe constraint
                # M[p] - I[t,p] + O[t,p] <= 1 when y[t]=1
                result_token = marking_array[p_idx] - self.pn.I[t_idx, p_idx] + self.pn.O[t_idx, p_idx]
                # If result > 1, disable this transition
                if result_token > 1:
                    prob += y[t_idx] == 0
        
        # Solve ILP
        prob.solve(pulp.PULP_CBC_CMD(msg=False))
        
        # Check result
        if pulp.LpStatus[prob.status] == 'Optimal':
            objective_value = pulp.value(prob.objective)
            return objective_value == 0 # type: ignore
        else:
            return True

