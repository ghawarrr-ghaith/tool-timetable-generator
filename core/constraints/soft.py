from typing import Dict, Any, List, Optional
from ortools.sat.python import cp_model
from .base import Constraint

class MinimizeStudentGaps(Constraint):
    @property
    def name(self) -> str:
        return "minimize_student_gaps"

    def apply(self, model: cp_model.CpModel, assignments: Dict[str, Any], context: Any) -> Optional[List[Any]]:
        # Simplified Gap Minimization:
        # For each group and day, maximize adjacent sessions.
        # This is complex to model strictly as "gaps" without creating many vars.
        # Heuristic: Reward consecutive slots.
        
        # If group G has session at T and T+1, reward = weight.
        
        terms = []
        weight = self.weight if self.weight else 10
        
        # 1. Map slots to linear index or just check adjacencies
        # (day, time_index) -> vars
        
        # Pre-process: Group vars by (group_id, day) -> [(time, var)]
        group_day_vars = {}
        
        for var_name, var in assignments.items():
            parts = var_name.split('_')
            session_id = '_'.join(parts[:-3])
            day = int(parts[-3])
            time_str = parts[-2]
            hour = int(time_str[:2])
            
            session = context.get_session(session_id)
            if not session: continue
            
            group_id = session.group.id
            
            key = (group_id, day)
            if key not in group_day_vars:
                group_day_vars[key] = []
            
            # Simplified time index: assume slots are ordered or just hour
            group_day_vars[key].append((hour, var))
            
        for key, slots in group_day_vars.items():
            # Sort by time
            slots.sort(key=lambda x: x[0])
            
            # Check adjacent pairs
            for i in range(len(slots) - 1):
                t1, v1 = slots[i]
                t2, v2 = slots[i+1]
                
                # If times are adjacent (e.g. 8 and 10, assuming 2h blocks)
                # Let's say diff is <= 2 hours
                if t2 - t1 <= 2:
                    # Bool var for "both assigned"
                    # b = v1 AND v2
                    # model.AddMultiplicationEquality(b, [v1, v2]) 
                    # But maximizing sum(b) is hard if b is variable.
                    
                    # Alternative: soft constraint "v1 implies v2" or just pair reward?
                    # In Maximize(sum), we can add (v1 * v2) which is quadratic? No.
                    # We need a linear intermediate var `consecutive_ij` <=> v1 and v2
                    
                    consecutive = model.NewBoolVar(f"con_adj_{key}_{t1}_{t2}")
                    model.AddBoolAnd([v1, v2]).OnlyEnforceIf(consecutive)
                    model.AddBoolOr([v1.Not(), v2.Not()]).OnlyEnforceIf(consecutive.Not())
                    
                    terms.append(consecutive * weight)
                    
        return terms

class ProfessorPreferences(Constraint):
    @property
    def name(self) -> str:
        return "professor_preferences"

    def apply(self, model: cp_model.CpModel, assignments: Dict[str, Any], context: Any) -> Optional[List[Any]]:
        terms = []
        weight = self.weight if self.weight else 5
        
        for var_name, var in assignments.items():
            parts = var_name.split('_')
            session_id = '_'.join(parts[:-3])
            day = int(parts[-3])
            time_str = parts[-2]
            hour = int(time_str[:2])
            minute = int(time_str[2:])
            
            session = context.get_session(session_id)
            if not session: continue
            
            prof = session.professor
            
            # Check if this slot is preferred
            # Simplify: Context lookup would be expensive inside loop loop?
            # optimization: pre-calculate preferred slots map
            
            for slot in prof.preferred_slots:
                 if slot.day == day and slot.start_time.hour == hour and slot.start_time.minute == minute:
                     terms.append(var * weight)
                     break
                     
        return terms
