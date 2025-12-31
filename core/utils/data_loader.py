import json
from datetime import time
from typing import Dict, List, Tuple, Any, Optional
from ..domain.resource import Room, Professor, SubjectLevel
from ..domain.session import Session, SessionType
from ..domain.enums import RoomType, WeekPattern
from ..domain.group import MainGroup, TDGroup, TPGroup
from ..domain.time import TimeSlot

class DataLoader:
    def __init__(self, config_path: str):
        self.config_path = config_path

    def load_data(self) -> Tuple[List[Session], List[Room], List[Professor], List[TimeSlot], Dict[str, Any]]:
        with open(self.config_path, 'r') as f:
            data = json.load(f)

        # 1. Load Rooms
        rooms = []
        for r_data in data.get('rooms', []):
            try:
                rooms.append(Room(
                    id=r_data['id'],
                    type=RoomType[r_data['type']],
                    capacity=r_data['capacity'],
                    features=set(r_data.get('features', []))
                ))
            except KeyError as e:
                print(f"Error loading room {r_data.get('id')}: {e}")
                raise

        # 2. Load Professors
        professors = []
        prof_map = {}
        for p_data in data.get('professors', []):
            subject_levels = {
                SubjectLevel(sl['subject'], sl['grade'], sl['speciality']) 
                for sl in p_data.get('subject_levels', [])
            }
            available_slots = self._parse_slots(p_data.get('available_slots', []))
            
            p = Professor(
                id=p_data['id'],
                name=p_data['name'],
                subject_levels=subject_levels,
                available_slots=available_slots,
                max_hours_per_day=p_data.get('max_hours_per_day', 6)
            )
            professors.append(p)
            prof_map[p.id] = p

        # 3. Load Groups
        groups_map = self._load_groups(data.get('classes', []))

        # 4. Load Sessions
        sessions = []
        for s_data in data.get('sessions', []):
            prof_id = s_data.get('professor_id')
            professor = prof_map.get(prof_id)
            if not professor:
                print(f"Warning: Professor {prof_id} not found for session {s_data['id']}")
                continue

            group_id = s_data['group']
            group = groups_map.get(group_id)
            if not group:
                print(f"Warning: Group {group_id} not found for session {s_data['id']}")
                continue

            try:
                sessions.append(Session(
                    id=s_data['id'],
                    subject=s_data['subject'],
                    type=SessionType[s_data['type']],
                    room_type=RoomType[s_data['room_type']],
                    professor=professor,
                    group=group,
                    required_features=set(s_data.get('required_features', [])),
                    priority=s_data.get('priority', 1)
                ))
            except KeyError as e:
                print(f"Error loading session {s_data.get('id')}: {e}")
                raise

        # 5. Generate TimeSlots
        time_slots = self._generate_default_slots()

        # 6. Load Rules
        rules = data.get('rules', {})

        return sessions, rooms, professors, time_slots, rules

    def _load_groups(self, classes_data: List[Dict]) -> Dict[str, Any]:
        groups_map = {}
        for cls_data in classes_data:
            class_name = cls_data['class_name']
            grade = cls_data['grade']
            speciality = cls_data['speciality']
            
            for grp_data in cls_data.get('groups', []):
                main_group_id = f"{class_name}.{grp_data['group_name']}"
                
                td_groups = []
                for td_data in grp_data.get('td_groups', []):
                    td_id = f"{main_group_id}.{td_data['td_name']}"
                    
                    tp_groups = []
                    for tp_data in td_data.get('tp_groups', []):
                        tp_id = f"{td_id}.{tp_data['tp_name']}"
                        tp_group = TPGroup(
                            id=tp_id,
                            name=tp_data['tp_name'],
                            size=20, 
                            grade=grade, 
                            speciality=speciality,
                            parent_td_id=td_id
                        )
                        tp_groups.append(tp_group)
                        groups_map[tp_id] = tp_group
                    
                    td_group = TDGroup(
                        id=td_id,
                        name=td_data['td_name'],
                        size=len(tp_groups) * 20,
                        grade=grade,
                        speciality=speciality,
                        tp_groups=tp_groups,
                        parent_group_id=main_group_id
                    )
                    td_groups.append(td_group)
                    groups_map[td_id] = td_group

                main_group = MainGroup(
                    id=main_group_id,
                    name=grp_data['group_name'],
                    size=len(td_groups) * 40,
                    grade=grade,
                    speciality=speciality,
                    td_groups=td_groups
                )
                groups_map[main_group_id] = main_group
        
        return groups_map

    def _parse_slots(self, slots_data) -> set[TimeSlot]:
        if not slots_data:
            return self._generate_default_slots_set()
        return self._generate_default_slots_set()

    def _generate_default_slots_set(self) -> set[TimeSlot]:
        return set(self._generate_default_slots())

    def _generate_default_slots(self) -> List[TimeSlot]:
        slots = []
        for day in range(5):
            for hour in range(8, 17):
                 if hour != 12: 
                    slots.append(TimeSlot(
                        time(hour, 30),
                        time((hour + 1) % 24, 45),
                        day
                    ))
        return slots
