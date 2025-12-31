from dataclasses import dataclass, field
from typing import Set, List
from .enums import RoomType
from .time import TimeSlot

@dataclass(frozen=True)
class SubjectLevel:
    subject: str
    grade: int
    speciality: str

    def __hash__(self):
        return hash((self.subject, self.grade, self.speciality))

@dataclass
class Room:
    id: str
    type: RoomType
    capacity: int
    features: Set[str] = field(default_factory=set)

@dataclass
class Professor:
    id: str
    name: str
    subject_levels: Set[SubjectLevel]
    available_slots: Set[TimeSlot]
    preferred_slots: Set[TimeSlot] = field(default_factory=set)
    max_hours_per_day: int = 6

    def __post_init__(self):
        # Type safety conversions if needed
        if not isinstance(self.subject_levels, set):
            object.__setattr__(self, 'subject_levels', set(self.subject_levels))
        if not isinstance(self.available_slots, set):
            object.__setattr__(self, 'available_slots', set(self.available_slots))
        if not isinstance(self.preferred_slots, set):
            object.__setattr__(self, 'preferred_slots', set(self.preferred_slots))

    def can_teach(self, subject: str, grade: int, speciality: str) -> bool:
        return any(sl.subject == subject and sl.grade == grade and sl.speciality == speciality 
                  for sl in self.subject_levels)
