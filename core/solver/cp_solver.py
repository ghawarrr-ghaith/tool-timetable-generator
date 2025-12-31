from ortools.sat.python import cp_model
from typing import List, Dict, Optional, Any
from ..domain.session import Session
from ..domain.resource import Room, Professor
from ..domain.time import TimeSlot
from ..constraints.base import Constraint
from datetime import time

class SolverContext:
    def __init__(self, sessions: List[Session], rooms: List[Room], professors: List[Professor], time_slots: List[TimeSlot]):
        self.sessions = {s.id: s for s in sessions}
        self.rooms = {r.id: r for r in rooms}
        self.professors = {p.id: p for p in professors}
        self.time_slots = time_slots

    def get_session(self, session_id: str) -> Optional[Session]:
        return self.sessions.get(session_id)

class CPSolver:
    def __init__(self, constraints: List[Constraint]):
        self.constraints = constraints
        self.model = cp_model.CpModel()
        self.solver = cp_model.CpSolver()

    def solve(self, sessions: List[Session], rooms: List[Room], professors: List[Professor], time_slots: List[TimeSlot]) -> Optional[Dict]:
        assignments = {}
        context = SolverContext(sessions, rooms, professors, time_slots)
        
        # 1. Create variables
        for session in sessions:
            for slot in time_slots:
                valid_rooms = [r for r in rooms if r.type == session.room_type and r.capacity >= session.group.size]
                
                for room in valid_rooms:
                    time_str = f"{slot.start_time.hour:02d}{slot.start_time.minute:02d}"
                    var_name = f"{session.id}_{slot.day}_{time_str}_{room.id}"
                    assignments[var_name] = self.model.NewBoolVar(var_name)

        # 2. Basic Constraints (Every session must be assigned exactly once)
        for session in sessions:
            session_vars = [v for k, v in assignments.items() if k.startswith(f"{session.id}_")]
            if session_vars:
                self.model.Add(sum(session_vars) == 1)
            else:
                print(f"Warning: No valid assignments possible for session {session.id}")
                return None

        # 3. Apply Pluggable Constraints
        objective_terms = []
        for constraint in self.constraints:
            print(f"Applying constraint: {constraint.name}")
            result = constraint.apply(self.model, assignments, context)
            
            if constraint.is_soft and result:
                # result is list of (bool_var, individual_weight) or just bool_var list if uniform weight?
                # Let's standardize on apply returning list of (bool_var/expr, satisfied_value)
                # But simplify:
                # If soft, apply() should create reified vars or return terms to maximize
                # For now let's assume result is None if handled internally, or list of terms to maximize
                pass 
            
            # If the constraint returns optimization terms (for soft constraints)
            if result:
                objective_terms.extend(result)

        # 4. Objective
        if objective_terms:
            self.model.Maximize(sum(objective_terms))

        # 5. Solve
        status = self.solver.Solve(self.model)
        
        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            print(f"Solution Status: {self.solver.StatusName(status)}")
            print(f"Objective Value: {self.solver.ObjectiveValue()}")
            return self._extract_solution(assignments, self.solver)
        
        print("No solution found. Attempting to diagnose...")
        self.diagnose_failure(sessions, rooms, professors, time_slots)
        return None

    def diagnose_failure(self, sessions, rooms, professors, time_slots):
        print("\n--- Conflict Diagnosis ---")
        # 1. Check Capacity Violations directly
        # Sum of all session sizes vs Sum of room capacities * time slots is a simpler check
        # But per-slot capacity is harder.
        
        total_session_hours = len(sessions) 
        total_room_slots = len(rooms) * len(time_slots)
        
        print(f"Total Sessions to schedule: {total_session_hours}")
        print(f"Total Room Slots available: {total_room_slots}")
        
        if total_session_hours > total_room_slots:
            print(f"CRITICAL: Not enough room slots! Shortage of {total_session_hours - total_room_slots} slots.")
            return

        # 2. Check Professor Availability limits
        for prof in professors:
            prof_sessions = [s for s in sessions if s.professor.id == prof.id]
            needed = len(prof_sessions)
            available = len(prof.available_slots) 
            if needed > available:
                print(f"CONFLICT: Professor {prof.name} ({prof.id}) needs {needed} slots but only has {available} available.")
        
        # 3. Check Room capability
        for session in sessions:
            valid_rooms = [r for r in rooms if r.type == session.room_type and r.capacity >= session.group.size]
            if not valid_rooms:
                print(f"CONFLICT: Session {session.id} (Size {session.group.size}, Type {session.room_type.value}) has NO compatible rooms.")

        print("Diagnosis complete. If no obvious conflicts listed, the issue is likely complex overlaps.")

    def _extract_solution(self, assignments, solver):
        solution = {}
        for k, v in assignments.items():
            if solver.Value(v) == 1:
                parts = k.split('_')
                session_id = '_'.join(parts[:-3])
                day = int(parts[-3])
                time_str = parts[-2]
                room_id = parts[-1]
                
                hour = int(time_str[:2])
                minute = int(time_str[2:])
                
                solution[session_id] = {
                    'day': day,
                    'time': f"{hour:02d}:{minute:02d}",
                    'room': room_id
                }
        return solution
