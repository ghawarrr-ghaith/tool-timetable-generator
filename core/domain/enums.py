from enum import Enum

class RoomType(str, Enum):
    LECTURE_HALL = "lecture_hall"
    TUTORIAL_ROOM = "tutorial_room"
    LAB = "lab"

class SessionType(str, Enum):
    LECTURE = "lecture"
    TUTORIAL = "tutorial"
    LAB = "lab"

class WeekPattern(str, Enum):
    WEEKLY = "weekly"
    BIWEEKLY_A = "week_a"
    BIWEEKLY_B = "week_b"
