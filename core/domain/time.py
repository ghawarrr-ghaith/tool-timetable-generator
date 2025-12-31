from dataclasses import dataclass
from datetime import time
from .enums import WeekPattern

@dataclass(frozen=True)
class TimeSlot:
    start_time: time
    end_time: time
    day: int  # 0-4 for Monday-Friday
    week: WeekPattern = WeekPattern.WEEKLY

    def __eq__(self, other):
        if not isinstance(other, TimeSlot):
            return False
        return (self.start_time == other.start_time and
                self.end_time == other.end_time and
                self.day == other.day and
                self.week == other.week)

    def __hash__(self):
        return hash((self.start_time, self.end_time, self.day, self.week))

    def overlaps(self, other: 'TimeSlot') -> bool:
        """Check if this time slot overlaps with another"""
        if self.day != other.day:
            return False
        if self.week != other.week and self.week != WeekPattern.WEEKLY and other.week != WeekPattern.WEEKLY:
            return False
        return (self.start_time < other.end_time and 
                self.end_time > other.start_time)
