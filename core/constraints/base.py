from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from ortools.sat.python import cp_model

class Constraint(ABC):
    """Base class for all timetable constraints."""
    
    def __init__(self, weight: Optional[int] = None):
        self.weight = weight

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique name of the constraint."""
        pass
    
    @property
    def is_soft(self) -> bool:
        """Return True if this is a soft constraint (has strict weight)."""
        return self.weight is not None

    @abstractmethod
    def apply(self, model: cp_model.CpModel, assignments: Dict[str, Any], context: Any) -> Optional[List[Any]]:
        """
        Apply the constraint to the model.
        
        Args:
            model: The OR-Tools CP model.
            assignments: Dictionary mapping assignment keys to model variables.
            context: Context object containing sessions, rooms, professors, slots, etc.
            
        Returns:
            Optional list of (boolean_variable, weight) tuples if this is a soft constraint.
            Returns None if it added hard constraints directly to the model.
        """
        pass
