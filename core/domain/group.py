from dataclasses import dataclass, field
from typing import List, Optional, Dict
from typing import ForwardRef

# Forward refs for type hinting circular dependencies if needed, 
# though here we can structure carefully.

@dataclass(frozen=True)
class TPGroup:
    id: str
    name: str
    size: int
    grade: int
    speciality: str
    parent_td_id: Optional[str] = None # Store ID instead of object reference for easier serialization
    
    def __hash__(self):
        return hash(self.id)

@dataclass(frozen=True)
class TDGroup:
    id: str
    name: str
    size: int
    grade: int
    speciality: str
    tp_groups: List[TPGroup] = field(default_factory=list)
    parent_group_id: Optional[str] = None

    def __hash__(self):
        return hash(self.id)

    def __post_init__(self):
        # Ensure tp_groups are proper objects if loaded from dict
        if self.tp_groups and isinstance(self.tp_groups[0], dict):
            # This logic might belong in a loader, but keeping it robust here for now or removal later.
            # Ideally data loading should handle type conversion.
            pass

@dataclass(frozen=True)
class MainGroup:
    id: str
    name: str
    size: int
    grade: int
    speciality: str
    td_groups: List[TDGroup] = field(default_factory=list)

    def __hash__(self):
        return hash(self.id)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'MainGroup':
        """Helper to create structure from dictionary config"""
        td_groups = []
        total_size = 0
        
        # We assume data matches the structure in original models.py for now
        # but cleaned up.
        for td_data in data.get('td_groups', []):
            tp_groups = []
            td_id = f"{data['group_name']}.{td_data['td_name']}"
            
            for tp_name in td_data.get('tp_groups', []):
                tp_id = f"{td_id}.{tp_name}"
                tp_groups.append(TPGroup(
                    id=tp_id,
                    name=tp_name,
                    size=1, # Default size
                    grade=data['grade'],
                    speciality=data['speciality'],
                    parent_td_id=td_id
                ))
            
            td_group = TDGroup(
                id=td_id,
                name=td_data['td_name'],
                size=len(td_data.get('tp_groups', [])), # Approximation
                grade=data['grade'],
                speciality=data['speciality'],
                tp_groups=tp_groups,
                parent_group_id=data['group_name']
            )
            td_groups.append(td_group)
            total_size += len(tp_groups) # Approximation

        return cls(
            id=data['group_name'],
            name=data['group_name'],
            size=total_size,
            grade=data['grade'],
            speciality=data['speciality'],
            td_groups=td_groups
        )
