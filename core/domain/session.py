from dataclasses import dataclass, field
from typing import Set, Union
from .enums import SessionType, RoomType, WeekPattern
from .resource import Professor
from .group import MainGroup, TDGroup, TPGroup

@dataclass
class Session:
    id: str
    subject: str
    type: SessionType
    room_type: RoomType
    professor: Professor
    group: Union[MainGroup, TDGroup, TPGroup]
    required_features: Set[str] = field(default_factory=set)
    week_pattern: WeekPattern = WeekPattern.WEEKLY
    priority: int = 1

    def __post_init__(self):
        if not isinstance(self.required_features, set):
            object.__setattr__(self, 'required_features', set(self.required_features))
