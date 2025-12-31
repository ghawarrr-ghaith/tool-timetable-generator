import argparse
import json
import sys
from core.utils.data_loader import DataLoader
from core.solver.cp_solver import CPSolver
from core.constraints.hard import SessionOverlapConstraint, RoomConflictConstraint, ProfessorAvailabilityConstraint
from core.constraints.soft import MinimizeStudentGaps, ProfessorPreferences

# Registry of available constraints
CONSTRAINT_REGISTRY = {
    "session_overlap": SessionOverlapConstraint,
    "room_conflict": RoomConflictConstraint,
    "professor_availability": ProfessorAvailabilityConstraint,
    "minimize_student_gaps": MinimizeStudentGaps,
    "professor_preferences": ProfessorPreferences
}

def main():
    parser = argparse.ArgumentParser(description="Timetable Generator")
    parser.add_argument('--config', type=str, required=True, help='Path to configuration JSON file')
    args = parser.parse_args()

    print(f"Loading configuration from {args.config}...")
    loader = DataLoader(args.config)
    
    try:
        sessions, rooms, professors, time_slots, rules_config = loader.load_data()
    except Exception as e:
        print(f"Error loading data: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    print(f"Loaded {len(sessions)} sessions, {len(rooms)} rooms, {len(professors)} professors.")

    # Dynamic Constraint Loading
    active_constraints = []
    
    # If no rules config, default to all hard constraints
    if not rules_config:
        print("No specific rules found in config. Using defaults.")
        active_constraints = [
            SessionOverlapConstraint(),
            RoomConflictConstraint(),
            ProfessorAvailabilityConstraint()
        ]
    else:
        for rule_name, rule_config in rules_config.items():
            if rule_config.get('active', True):
                if rule_name in CONSTRAINT_REGISTRY:
                    weight = rule_config.get('weight')
                    constraint_cls = CONSTRAINT_REGISTRY[rule_name]
                    # Instantiate with weight if strictly needed, though hard constraints usually ignore it
                    # But if we make them soft-able in future, passing weight is good.
                    print(f"Activating rule: {rule_name} (weight: {weight})")
                    active_constraints.append(constraint_cls(weight=weight))
                else:
                    print(f"Warning: Unknown rule '{rule_name}' in config. skipping.")

    print("Initializing Solver...")
    solver = CPSolver(active_constraints)
    
    print("Solving...")
    solution = solver.solve(sessions, rooms, professors, time_slots)
    
    if solution:
        print("\nSolution Found:")
        sorted_sol = sorted(solution.items(), key=lambda x: (x[1]['day'], x[1]['time']))
        
        days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
        
        for session_id, details in sorted_sol:
            day_str = days[details['day']]
            print(f"{day_str} {details['time']} | Room: {details['room']} | Session: {session_id}")
            
        with open('schedule_output.json', 'w') as f:
            json.dump(solution, f, indent=2)
        print("\nSchedule saved to schedule_output.json")
        
        # Generate HTML
        from core.utils.html_renderer import HTMLRenderer
        renderer = HTMLRenderer()
        # Create map for renderer
        session_map = {s.id: s for s in sessions}
        renderer.render(solution, session_map)
    else:
        print("\nNo solution found.")

if __name__ == "__main__":
    main()
