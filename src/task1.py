"""
Task 1: Petri Net Parser and Representation
Loads and represents Petri Nets from PNML files.
"""

import numpy as np
import xml.etree.ElementTree as ET
from typing import List, Optional


class PetriNet:
    """
    A class representing a Petri Net with places, transitions, and arc relations.
    
    Attributes:
        place_ids: List of unique place identifiers
        trans_ids: List of unique transition identifiers
        place_names: List of human-readable place names
        trans_names: List of human-readable transition names
        I: Input matrix (transitions x places) - arcs from places to transitions
        O: Output matrix (transitions x places) - arcs from transitions to places
        M0: Initial marking vector
    """
    
    def __init__(
        self,
        place_ids: List[str],
        trans_ids: List[str],
        place_names: List[Optional[str]],
        trans_names: List[Optional[str]],
        I: np.ndarray,   
        O: np.ndarray, 
        M0: np.ndarray
    ):
        """
        Initialize a Petri Net.
        
        Args:
            place_ids: List of place IDs
            trans_ids: List of transition IDs
            place_names: List of place names (can be None)
            trans_names: List of transition names (can be None)
            I: Input matrix (transitions x places)
            O: Output matrix (transitions x places)
            M0: Initial marking vector
        """
        self.place_ids = place_ids
        self.trans_ids = trans_ids
        self.place_names = place_names
        self.trans_names = trans_names
        self.I = I
        self.O = O
        self.M0 = M0

    @classmethod
    def from_pnml(cls, filename: str) -> "PetriNet":
        """
        Load a Petri Net from a PNML (Petri Net Markup Language) file.
        
        Args:
            filename: Path to the PNML file
            
        Returns:
            PetriNet object
        """
        # Parse the XML file
        tree = ET.parse(filename)
        root = tree.getroot()
        
        # Define namespace
        ns = {'pnml': 'http://www.pnml.org/version-2009/grammar/pnml'}
        
        # Extract places
        places = root.findall('.//pnml:place', ns)
        place_ids = []
        place_names = []
        initial_markings = {}
        
        for place in places:
            place_id = place.get('id')
            place_ids.append(place_id)
            
            # Get place name
            name_elem = place.find('.//pnml:name/pnml:text', ns)
            place_name = name_elem.text if name_elem is not None else None
            place_names.append(place_name)
            
            # Get initial marking (default to 0 if not specified)
            marking_elem = place.find('.//pnml:initialMarking/pnml:text', ns)
            if marking_elem is not None and marking_elem.text is not None:
                initial_markings[place_id] = int(marking_elem.text)
            else:
                initial_markings[place_id] = 0
        
        # Extract transitions
        transitions = root.findall('.//pnml:transition', ns)
        trans_ids = []
        trans_names = []
        
        for transition in transitions:
            trans_id = transition.get('id')
            trans_ids.append(trans_id)
            
            # Get transition name
            name_elem = transition.find('.//pnml:name/pnml:text', ns)
            trans_name = name_elem.text if name_elem is not None else None
            trans_names.append(trans_name)
        
        # Extract arcs
        arcs = root.findall('.//pnml:arc', ns)
        
        # Initialize I and O matrices
        num_places = len(place_ids)
        num_trans = len(trans_ids)
        I = np.zeros((num_trans, num_places), dtype=int)
        O = np.zeros((num_trans, num_places), dtype=int)
        
        # Build place and transition index mappings
        place_idx = {pid: i for i, pid in enumerate(place_ids)}
        trans_idx = {tid: i for i, tid in enumerate(trans_ids)}
        
        # Process arcs
        for arc in arcs:
            source = arc.get('source')
            target = arc.get('target')
            
            # Check if arc goes from place to transition (input)
            if source in place_idx and target in trans_idx:
                p_idx = place_idx[source]
                t_idx = trans_idx[target]
                I[t_idx][p_idx] = 1
            
            # Check if arc goes from transition to place (output)
            elif source in trans_idx and target in place_idx:
                t_idx = trans_idx[source]
                p_idx = place_idx[target]
                O[t_idx][p_idx] = 1
        
        # Build initial marking vector M0
        M0 = np.array([initial_markings[pid] for pid in place_ids], dtype=int)
        
        # Verify consistency
        cls._verify_consistency(place_ids, trans_ids, arcs)
        
        return cls(place_ids, trans_ids, place_names, trans_names, I, O, M0)
    
    @staticmethod
    def _verify_consistency(place_ids: List[str], trans_ids: List[str], arcs) -> None:
        """
        Verify the consistency of the Petri Net.
        Checks for missing arcs or nodes.
        
        Args:
            place_ids: List of place identifiers
            trans_ids: List of transition identifiers
            arcs: List of arc elements from PNML
            
        Raises:
            ValueError: If consistency check fails
        """
        place_set = set(place_ids)
        trans_set = set(trans_ids)
        
        # Check that all arc endpoints reference existing places/transitions
        for arc in arcs:
            source = arc.get('source')
            target = arc.get('target')
            
            # Verify source exists
            if source not in place_set and source not in trans_set:
                raise ValueError(f"Arc source '{source}' not found in places or transitions")
            
            # Verify target exists
            if target not in place_set and target not in trans_set:
                raise ValueError(f"Arc target '{target}' not found in places or transitions")
            
            # Verify arc connects place<->transition (not place<->place or trans<->trans)
            is_valid = (
                (source in place_set and target in trans_set) or
                (source in trans_set and target in place_set)
            )
            if not is_valid:
                raise ValueError(
                    f"Invalid arc from '{source}' to '{target}': "
                    f"Arcs must connect places to transitions or vice versa"
                )

    def __str__(self) -> str:
        """Return a string representation of the Petri Net."""
        s = []
        s.append("Places: " + str(self.place_ids))
        s.append("Place names: " + str(self.place_names))
        s.append("\nTransitions: " + str(self.trans_ids))
        s.append("Transition names: " + str(self.trans_names))
        s.append("\nI (input) matrix:")
        s.append(str(self.I))
        s.append("\nO (output) matrix:")
        s.append(str(self.O))
        s.append("\nInitial marking M0:")
        s.append(str(self.M0))
        return "\n".join(s)
