"""
Task 5: Marking Optimization
Finds the optimal marking that maximizes a linear objective function over reachable markings.
Reports running time for performance analysis.
"""

from typing import Tuple, List, Optional, Dict, Set, Any
from dd.autoref import BDD as BinaryDecisionDiagram
import numpy as np
import time
from pulp import (
    LpProblem, LpVariable, LpMinimize, LpMaximize, lpSum,
    LpStatusOptimal, LpStatus, PULP_CBC_CMD, GLPK_CMD, value
)
from typing import Dict, List, Optional, Set, Any
from src.task1 import PetriNet
import time


class Optimization:
    """
    Optimization over reachable markings using linear objective functions.
    Solves: maximize c^T · M, where M ∈ Reach(M0)
    Uses explicit enumeration over BDD-represented state space.
    """
    
    def __init__(self, manager: BinaryDecisionDiagram):
        """
        Initialize optimizer with a BDD manager.
        
        Args:
            manager: BDD manager for symbolic operations
        """
        self.manager = manager
        
    def maximize(
        self, 
        place_ids: List[str], 
        bdd: int, 
        c: np.ndarray
    ) -> Tuple[Optional[List[int]], Optional[int]]:
        """
        Find the reachable marking that maximizes c·M using explicit enumeration.
        Reports running time for performance evaluation.
        
        Args:
            place_ids: List of place identifiers
            bdd: BDD node representing the reachable state space
            c: Coefficient vector for the objective function
            
        Returns:
            Tuple of (optimal marking, optimal value). Returns (None, None) if no solution.
        """
        start_time = time.time()
        
        objective_coeffs = {place_ids[i]: float(c[i]) for i in range(len(place_ids))}
        
        reachable_markings = set()
        for point in self.manager.pick_iter(bdd, care_vars=place_ids):  # type: ignore
            marking_tuple = tuple(int(point.get(pid, 0)) for pid in place_ids)
            reachable_markings.add(marking_tuple)
        
        result = self._optimize_explicit(
            objective_coeffs=objective_coeffs,
            reachable_markings=reachable_markings,
            place_ids=place_ids,
            maximize=True
        )
        
        computation_time = time.time() - start_time
        print(f"Optimization time: {computation_time:.6f} seconds")
        
        return result
    
    def _optimize_explicit(self,
                          objective_coeffs: Dict[str, float],
                          reachable_markings: Set[Any],
                          place_ids: List[str],
                          maximize: bool) -> Tuple[Optional[List[int]], Optional[int]]:
        """
        Explicit enumeration optimization method.
        Iterates through all reachable markings to find optimal solution.
        """
        print(f"\n=== Optimization using Explicit Enumeration ===")
        print(f"Objective: {'maximize' if maximize else 'minimize'} ", end="")
        
        terms = [f"{coeff}*{place}" for place, coeff in objective_coeffs.items() if coeff != 0]
        print(" + ".join(terms))
        
        places = place_ids
        best_value = float('-inf') if maximize else float('inf')
        best_marking = None
        
        for marking_tuple in reachable_markings:
            marking = {places[i]: marking_tuple[i] for i in range(len(places))}
            
            obj_value = sum(objective_coeffs.get(place, 0) * tokens 
                          for place, tokens in marking.items())
            
            if maximize:
                if obj_value > best_value:
                    best_value = obj_value
                    best_marking = marking_tuple
            else:
                if obj_value < best_value:
                    best_value = obj_value
                    best_marking = marking_tuple
        
        if best_marking is not None:
            return list(best_marking), int(best_value)
        else:
            print(f"No optimal solution found")
            return None, None
    

class OptimizationILP:
    def __init__(self, petri_net: PetriNet):
        self.petri_net = petri_net
        self.places_id = petri_net.place_ids
        self.trans_id = petri_net.trans_ids
        self.initial_markings = {p : int(w) for p,w in zip(self.places_id,petri_net.M0)}
        self.IncidenceMatrix = {}
        self.PostIncidenceMatrix = {}
        for place_idx, place in enumerate(self.places_id):
            self.IncidenceMatrix[place] = {}
            for transition_idx, transition in enumerate(self.trans_id):
                self.IncidenceMatrix[place][transition] = -petri_net.I[transition_idx][place_idx]
        
        for place_idx, place in enumerate(self.places_id):
            self.PostIncidenceMatrix[place] = {}
            for transition_idx, transition in enumerate(self.trans_id):
                self.IncidenceMatrix[place][transition] += petri_net.O[transition_idx][place_idx]
                self.PostIncidenceMatrix[place][transition] = petri_net.O[transition_idx][place_idx]
    
    def optimize(self, objective_coeffs: List, maximize: bool) -> Tuple[Optional[List[int]], Optional[int]]:
        print(f"\n=== Optimization using ILP ===")
        print(f"Objective: {'maximize' if maximize else 'minimize'} ", end="")
        terms = [f"{coeff}*{place}" for coeff, place in zip(objective_coeffs,self.places_id) if coeff != 0]
        print(" + ".join(terms))
        
        trivial_solution = sum([p*w for p,w in zip(self.petri_net.M0,objective_coeffs)])
        trivial_solution_state = self.petri_net.M0
        
        for i in range(1,5):
            curr_solution_state, curr_solution = self._optimize_exactly_k_ilp(objective_coeffs,maximize,i)
            if curr_solution_state is None:
                continue
            if maximize and curr_solution > trivial_solution:# type: ignore
                trivial_solution_state = curr_solution_state
                trivial_solution = curr_solution
            elif not maximize and curr_solution < trivial_solution:# type: ignore
                trivial_solution = curr_solution
                trivial_solution_state = curr_solution_state
        
        nontrivial_solution_state, nontrivial_solution = self._optimize_k_ilp(objective_coeffs,maximize,5)
        if nontrivial_solution_state is None:
            return trivial_solution_state, trivial_solution# type: ignore
        if maximize and trivial_solution > nontrivial_solution:# type: ignore
            return trivial_solution_state, trivial_solution# type: ignore
        elif not maximize and trivial_solution < nontrivial_solution:# type: ignore
            return trivial_solution_state, trivial_solution# type: ignore
        return nontrivial_solution_state, nontrivial_solution
    
    def _optimize_exactly_k_ilp(self,
                        objective_coeffs: List,
                        maximize: bool,
                        k: int) -> Tuple[Optional[List[int]], Optional[int]]:
        places = self.places_id
        transitions = self.trans_id
        initial_markings = self.initial_markings
        
        IncidenceMatrix = self.IncidenceMatrix
        PostIncidenceMatrix = self.PostIncidenceMatrix
        marking_vars = {}
        single_transition_vectors = {}
        
        prob = LpProblem("State_Space_Optimization", LpMaximize if maximize else LpMinimize)
        
        for e in [f"e{i}" for i in range(k)]:
            single_transition_vectors[e] = {t: LpVariable(f"{e}_{t}", lowBound=0, upBound=1, cat="Integer") for t in transitions}
        
        for place in places:
            marking_vars[place] = LpVariable(f"M_{place}", lowBound=0,upBound=1, cat='Integer')
        
        parikh_mapping = {t: LpVariable(f"x_{t}",lowBound=0,cat='Integer') for t in transitions}
        
        # First Equation marking_vars == initial_marking + IncidenceMatrix*parikh_mapping
        for place in places:
            prob += marking_vars[place] - initial_markings[place] - lpSum([IncidenceMatrix[place][t] * parikh_mapping[t] for t in transitions]) == 0
        # Second Equation marking_vars - POST*e0 >= 0
        for place in places:
            prob += marking_vars[place] - lpSum([PostIncidenceMatrix[place][t] * single_transition_vectors["e0"][t] for t in transitions]) >= 0
        # Third Equation (Generalization) marking_vars - IncidenceMatrix*(e0 + e(k-2))
        for e in single_transition_vectors:
            if e == "e0":
                continue
            for place in places:
                culmulative_sum = []
                for e_nod in single_transition_vectors:
                    if e_nod == e: 
                        break
                    for t in transitions:
                        culmulative_sum.append(IncidenceMatrix[place][t] * single_transition_vectors[e_nod][t])
                prob += marking_vars[place] - lpSum(culmulative_sum) - lpSum([PostIncidenceMatrix[place][t] * single_transition_vectors[e][t] for t in transitions]) >= 0
        # Fourth Equation (Ensuring exactly k transitions)
        for t in transitions:
            prob += parikh_mapping[t] - lpSum([single_transition_vectors[e][t] for e in single_transition_vectors]) == 0
        
        # Ensuring the single transition vectors are unit vectors
        for e in single_transition_vectors:
            prob += lpSum([single_transition_vectors[e][t] for t in transitions]) == 1
        
        # Objective function
        
        prob += lpSum([objective_coeffs[idx_p] * marking_vars[p] for idx_p, p in enumerate(places)])
        
        prob.solve(PULP_CBC_CMD(msg=False))
        
        if prob.status == LpStatusOptimal:
            optimal_marking = []
            for place in places:
                optimal_marking.append(int(value(marking_vars[place])))
                
            obj_value = int(value(prob.objective)) # type: ignore
            
            # print(f"Parikh mapping of transitions: ")
            # for t in transitions:
            #     print(f"  {t}: {parikh_mapping[t].varValue}")
            # print(f"Optimal solution found!")
            # print(f"Objective value: {obj_value}")
            # print(f"Optimal marking:")
            # for place in places:
            #     print(f"  {self.idPlaceNameMap[place]}: {optimal_marking[place]}")
            
            return (optimal_marking,obj_value)
        else:
            return (None,None) # type: ignore
    
    def _optimize_k_ilp(self,
                     objective_coeffs: List,
                     maximize: bool,
                     k: int) -> Tuple[Optional[List[int]], Optional[int]]:
        
        # print(f"\n=== Optimization using ILP ===")
        # print(f"\nUsing predetermined predecessor parameter k = {k}")
        # print(f"Objective: {'maximize' if maximize else 'minimize'} ", end="")
        
        # terms = [f"{coeff}*{place}" for coeff, place in zip(objective_coeffs,self.places_id) if coeff != 0]
        # print(" + ".join(terms))
        
        places = self.places_id
        transitions = self.trans_id
        initial_markings = self.initial_markings
        
        IncidenceMatrix = self.IncidenceMatrix
        PostIncidenceMatrix = self.PostIncidenceMatrix
        marking_vars = {}
        single_transition_vectors = {}
                
        prob = LpProblem("State_Space_Optimization", LpMaximize if maximize else LpMinimize)
        
        for e in [f"e{i}" for i in range(k)]:
            single_transition_vectors[e] = {t : LpVariable(f"{e}_{t}", lowBound=0, upBound=1, cat="Integer") for t in transitions}
        
        for place in places:
            marking_vars[place] = LpVariable(f"M_{place}", lowBound=0, upBound=1, cat='Integer')
        
        parikh_mapping = {t : LpVariable(f"x_{t}", lowBound=0, cat='Integer') for t in transitions}
        
        # First Equation marking_vars == initial_marking + IncidenceMatrix*parikh_mapping
        for place in places:
            prob += marking_vars[place] - initial_markings[place] - lpSum([IncidenceMatrix[place][t] * parikh_mapping[t] for t in transitions]) == 0
        # Second Equation marking_vars - POST*e0 >= 0
        for place in places:
            prob += marking_vars[place] - lpSum([PostIncidenceMatrix[place][t] * single_transition_vectors["e0"][t] for t in transitions]) >= 0
        # Third Equation (Generalization) marking_vars - IncidenceMatrix*(e0 + e(k-2))
        for e in single_transition_vectors:
            if e == "e0":
                continue
            for place in places:
                culmulative_sum = []
                for e_nod in single_transition_vectors:
                    if e_nod == e: 
                        break
                    for t in transitions:
                        culmulative_sum.append(IncidenceMatrix[place][t] * single_transition_vectors[e_nod][t])
                prob += marking_vars[place] - lpSum(culmulative_sum) - lpSum([PostIncidenceMatrix[place][t] * single_transition_vectors[e][t] for t in transitions]) >= 0
        # Fourth Equation (Ensuring correct Parikh Mapping)
        for t in transitions:
            prob += parikh_mapping[t] - lpSum([single_transition_vectors[e][t] for e in single_transition_vectors]) >= 0
        
        # Ensuring the single transition vectors are unit vectors
        for e in single_transition_vectors:
            prob += lpSum([single_transition_vectors[e][t] for t in transitions]) == 1
        
        # Objective function
        
        prob += lpSum([objective_coeffs[idx_p] * marking_vars[p] for idx_p, p in enumerate(places)])
        
        prob.solve(PULP_CBC_CMD(msg=False))
        
        if prob.status == LpStatusOptimal:
            optimal_marking = []
            for place in places:
                optimal_marking.append(int(value(marking_vars[place])))
                
            obj_value = int(value(prob.objective)) # type: ignore
            
            # print(f"Parikh mapping of transitions: ")
            # for t in transitions:
            #     print(f"  {t}: {parikh_mapping[t].varValue}")
            # print(f"Optimal solution found!")
            # print(f"Objective value: {obj_value}")
            # print(f"Optimal marking:")
            # for place in places:
            #     print(f"  {self.idPlaceNameMap[place]}: {optimal_marking[place]}")
            
            return (optimal_marking,obj_value)
        else:
            return (None,None) # type: ignore
