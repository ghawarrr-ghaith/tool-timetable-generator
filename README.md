# Timetable Generator

A powerful, automated university timetable generation system built with Python and Google OR-Tools. This refined version features dynamic rule configuration, advanced optimization, and premium HTML visualization.

## ✨ Features

- **Automated Scheduling**: Automatically assigns Lectures, Tutorials, and Labs to appropriate slots.
- **Dynamic Configuration**: Control all constraints and rules via `config.json` without touching code.
- **Advanced Optimization**:
    - **Hard Constraints**: No overlaps (Professor/Room/Group), Room Capacity, Professor Availability.
    - **Soft Constraints**: Minimizes student schedule gaps, respects professor time preferences.
    - **Hierarchical Conflict Resolution**: Correctly handles nested student groups (e.g., `Classroom 101` vs `Lab Group A`).
- **Premium Visualization**: Generates a beautiful, responsive HTML timetable (`schedule.html`) with a modern dark mode grid layout.
- **Conflict Analysis**: Provides diagnostic feedback if no schedule can be found.

## 🚀 Installation

1. Clone the repository:
   ```bash
   git clone [your-repo-url]
   cd timetable-gen
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 🛠️ Usage

1. **Configure**: Edit `config.json` to define your requirements.
   - **Rules**: Enable/disable constraints and set weights.
   - **Resources**: Define `Classrooms`, `Halls`, `Labs` and `Professors`.
   - **Sessions**: Define classes with specific types: `LECTURE`, `TUTORIAL`, `LAB`.

2. **Run**:
   ```bash
   python main.py --config config.json
   ```

3. **View**: Open the generated `schedule.html` file in your browser to see the result.

## ⚙️ Configuration (`config.json`)

The system is fully data-driven. Key sections:

### Rules
Control the solver behavior dynamically:
```json
"rules": {
    "session_overlap": { "active": true },
    "minimize_student_gaps": { "active": true, "weight": 10 }
}
```

### Terminology
The system uses standard English university terms:
- **Session Types**: `LECTURE`, `TUTORIAL`, `LAB`
- **Room Types**: `LECTURE_HALL`, `TUTORIAL_ROOM`, `LAB`

### Hierarchical Groups
Support for complex group structures:
```json
"groups": [
    {
        "group_name": "A",
        "td_groups": [
            { "td_name": "TUT1", "tp_groups": [ {"tp_name": "LAB1"} ] }
        ]
    }
]
```

## 📁 Project Structure

- `main.py`: Entry point for the application.
- `core/`: Core package.
    - `constraints/`: Logic for Hard and Soft constraints.
    - `solver/`: CP-SAT solver implementation.
    - `domain/`: Data models (Session, Room, Professor).
    - `utils/`: Data loading and HTML rendering.
- `config.json`: Central configuration file.
- `schedule.html`: Visual output.

## 🔧 Requirements

- Python 3.9+
- Google OR-Tools
