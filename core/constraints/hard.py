from typing import Dict, Any, List, Optional
from ortools.sat.python import cp_model
from .base import Constraint

class SessionOverlapConstraint(Constraint):
    @property
    def name(self) -> str:
        return "session_overlap"

    def apply(self, model: cp_model.CpModel, assignments: Dict[str, Any], context: Any) -> Optional[List[Any]]:
        """Ensure no two sessions for the same student group (or related groups) overlap."""
        
        # We need to detect conflicts between:
        # 1. Exact matches (Group A vs Group A)
        # 2. Parent-Child matches (Group A vs Group A.B)
        
        # Strategy: For each session, expand its group ID into a set of "involved IDs".
        # e.g., "LSI1.A.TD1" -> {"LSI1.A.TD1", "LSI1.A", "LSI1"} (Ancestors)
        # AND check if any OTHER scheduled session is a descendant?
        # Simpler: Two sessions conflict if one's group ID starts with the other's group ID (assuming dot notation hierarchy).
        
        # Collect all sessions by (day, time)
        slot_sessions = {} # (day, time) -> list of (session, var)
        
        for var_name, var in assignments.items():
            parts = var_name.split('_')
            session_id = '_'.join(parts[:-3])
            day = parts[-3]
            time_str = parts[-2]
            
            session = context.get_session(session_id)
            if not session: continue
            
            key = (day, time_str)
            if key not in slot_sessions:
                slot_sessions[key] = []
            slot_sessions[key].append((session, var))
            
        # For each slot, check all pairs
        for key, sessions_in_slot in slot_sessions.items():
            # If only 1 session, no conflict possible (unless self-conflict which is handled elsewhere)
            if len(sessions_in_slot) < 2:
                continue
                
            # Naive O(N^2) check per slot since N is small (num rooms/concurrent sessions)
            for i in range(len(sessions_in_slot)):
                for j in range(i + 1, len(sessions_in_slot)):
                    s1, v1 = sessions_in_slot[i]
                    s2, v2 = sessions_in_slot[j]
                    
                    g1 = s1.group.id
                    g2 = s2.group.id
                    
                    # Check for overlap
                    # Assuming IDs are like "Parent.Child.SubChild"
                    # Conflict if g1 is prefix of g2 OR g2 is prefix of g1
                    # Add distinct check to avoid self-match if logic changes
                    
                    if g1 == g2 or g1.startswith(g2 + ".") or g2.startswith(g1 + "."):
                        # Conflict!
                        model.Add(v1 + v2 <= 1)

        return None

class RoomConflictConstraint(Constraint):
    @property
    def name(self) -> str:
        return "room_conflict"

    def apply(self, model: cp_model.CpModel, assignments: Dict[str, Any], context: Any) -> Optional[List[Any]]:
        """Ensure no two sessions in the same room at the same time."""
        slot_room_vars = {}
        
        for var_name, var in assignments.items():
            parts = var_name.split('_')
            day = parts[-3]
            time_str = parts[-2]
            room_id = parts[-1]
            
            key = (day, time_str, room_id)
            if key not in slot_room_vars:
                slot_room_vars[key] = []
            slot_room_vars[key].append(var)
            
        for key, vars_list in slot_room_vars.items():
            if len(vars_list) > 1:
                model.Add(sum(vars_list) <= 1)
        return None

class ProfessorAvailabilityConstraint(Constraint):
    @property
    def name(self) -> str:
        return "professor_availability"

    def apply(self, model: cp_model.CpModel, assignments: Dict[str, Any], context: Any) -> Optional[List[Any]]:
        prof_slot_vars = {} 
        
        for var_name, var in assignments.items():
            parts = var_name.split('_')
            session_id = '_'.join(parts[:-3])
            day = int(parts[-3])
            time_str = parts[-2]
            hour = int(time_str[:2])
            minute = int(time_str[2:])
            
            session = context.get_session(session_id)
            if not session: 
                continue
                
            prof = session.professor
            
            is_available = False
            for slot in prof.available_slots:
                if slot.day == day and slot.start_time.hour == hour and slot.start_time.minute == minute:
                    is_available = True
                    break
            
            if not is_available:
                model.Add(var == 0)
            
            key = (prof.id, day, time_str)
            if key not in prof_slot_vars:
                prof_slot_vars[key] = []
            prof_slot_vars[key].append(var)

        for key, vars_list in prof_slot_vars.items():
             if len(vars_list) > 1:
                model.Add(sum(vars_list) <= 1)
        return None
