"""
Task 3: BDD-based Reachability Analysis
Uses Binary Decision Diagrams to symbolically represent and compute reachable markings.
Implements symbolic computation with iterative image computation.
"""

from typing import Tuple, Dict, List
from dd.autoref import BDD as BinaryDecisionDiagram
from .task1 import PetriNet
import numpy as np
import time


class BDD:
    """
    Binary Decision Diagram based reachability analysis for Petri Nets.
    Uses symbolic computation with iterative image computation.
    """
    
    def __init__(self, petri_net: PetriNet, manager: BinaryDecisionDiagram):
        """
        Initialize BDD analyzer with a Petri Net and BDD manager.
        
        Args:
            petri_net: The Petri Net to analyze
            manager: BDD manager for symbolic operations
        """
        self.pn = petri_net
        self.manager = manager
        self.primed_vars: Dict[str, str] = {}
        self._setup_primed_variables()
        # Enable dynamic reordering to help manage memory usage
        self.manager.configure(reordering=True)
        
    def _setup_primed_variables(self):
        """Setup primed variables for transition relations"""
        places = self.pn.place_ids
        primed_places = [p + "'" for p in places]
        self.manager.declare(*places, *primed_places)
        self.primed_vars = {p: p + "'" for p in places}
        
    def compute_reachable(self, report_time: bool = False) -> Tuple:
        """
        Compute all reachable markings using symbolic BDD representation.
        Uses fixed-point computation with existential quantification.
        
        Args:
            report_time: If True, includes execution time in the return tuple
        
        Returns:
            If report_time=False: Tuple of (BDD node, count)
            If report_time=True: Tuple of (BDD node, count, time in seconds)
        """
        start_time = time.time()
        
        # Build global transition relation R = OR over all transitions
        R_global = self.manager.false
        for t_idx in range(len(self.pn.trans_ids)):
            t_bdd = self._build_transition_bdd(t_idx)
            R_global = R_global | t_bdd
        
        # Initial reachable set R = {M0}
        initial_cube = dict(zip(self.pn.place_ids, self.pn.M0))
        R = self.manager.cube(initial_cube)
        F = R
        
        current_vars = list(self.pn.place_ids)
        
        while True:
            # Post(F) = ∃(current_vars) [ F(current) & R_global(current, next) ]
            combined = F & R_global
            newF = self.manager.exist(current_vars, combined)
            # Rename primed vars back to current
            var_mapping = {self.primed_vars[p]: p for p in self.pn.place_ids}
            newF = self.manager.let(var_mapping, newF)
            newF = newF & ~R
            if newF == self.manager.false:
                break
            R = R | newF
            F = newF
        
        count = self.manager.count(R, nvars=len(self.pn.place_ids))
        elapsed_time = time.time() - start_time
        
        if report_time:
            print(f"BDD reachability computation time: {elapsed_time:.6f} seconds")
            return R, int(count), elapsed_time
        else:
            return R, int(count)
    
    def _build_transition_bdd(self, t_idx: int):
        """
        Build the transition BDD for a single transition.
        Returns BDD representing the transition relation: enable & effect
        """
        # enable part: AND over input places AND output places must be empty (1-safe)
        enable = self.manager.true
        for p_idx, place_id in enumerate(self.pn.place_ids):
            if self.pn.I[t_idx, p_idx] > 0:
                enable &= self.manager.var(place_id)
            if self.pn.O[t_idx, p_idx] > 0:
                enable &= ~self.manager.var(place_id)
        
        # effect part: next marking
        effect = self.manager.true
        for p_idx, place_id in enumerate(self.pn.place_ids):
            produced = self.pn.O[t_idx, p_idx] > 0
            consumed = self.pn.I[t_idx, p_idx] > 0
            if produced:
                effect &= self.manager.var(self.primed_vars[place_id])
            elif consumed:
                effect &= ~self.manager.var(self.primed_vars[place_id])
            else:
                # No change: M' = M, i.e., p' iff p
                iff = self.manager.apply('or',
                    self.manager.apply('and', self.manager.var(place_id), self.manager.var(self.primed_vars[place_id])),
                    self.manager.apply('and', 
                        self.manager.apply('not', self.manager.var(place_id)),
                        self.manager.apply('not', self.manager.var(self.primed_vars[place_id]))))
                effect &= iff
        
        return enable & effect
    

