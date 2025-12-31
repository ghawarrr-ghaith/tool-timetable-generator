import json
from datetime import time

class HTMLRenderer:
    def __init__(self, output_path: str = "schedule.html"):
        self.output_path = output_path

    def render(self, solution: dict, sessions_map: dict):
        html = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>University Timetable</title>
            <link rel="preconnect" href="https://fonts.googleapis.com">
            <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
            <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
            <style>
                :root {
                    --bg: #0f172a;
                    --surface: #1e293b;
                    --primary: #3b82f6;
                    --text: #f8fafc;
                    --text-secondary: #94a3b8;
                    --border: #334155;
                    --slot-height: 120px;
                }

                * { box-sizing: border-box; margin: 0; padding: 0; }

                body {
                    font-family: 'Outfit', sans-serif;
                    background-color: var(--bg);
                    color: var(--text);
                    padding: 40px;
                    min-height: 100vh;
                }

                .session-meta {
                    font-size: 0.75rem;
                    color: var(--text-secondary);
                    display: flex;
                    flex-direction: column;
                    gap: 6px;
                    margin-top: auto;
                }
                
                .session-meta span {
                    display: block;
                }

                h1 {
                    text-align: center;
                    margin-bottom: 40px;
                    font-weight: 700;
                    letter-spacing: -1px;
                    font-size: 2.5rem;
                    background: linear-gradient(to right, #60a5fa, #a78bfa);
                    -webkit-background-clip: text;
                    background-clip: text;
                    -webkit-text-fill-color: transparent;
                }

                .timetable-container {
                    display: grid;
                    grid-template-columns: 80px repeat(5, 1fr);
                    gap: 1px;
                    background: var(--border);
                    border: 1px solid var(--border);
                    border-radius: 12px;
                    overflow: hidden;
                    box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
                }

                .header {
                    background: var(--surface);
                    padding: 20px;
                    text-align: center;
                    font-weight: 600;
                    color: var(--text-secondary);
                    text-transform: uppercase;
                    letter-spacing: 1px;
                    font-size: 0.85rem;
                }

                .time-column {
                    display: grid;
                    grid-template-rows: repeat(9, var(--slot-height));
                    background: var(--surface);
                }

                .time-slot {
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    border-bottom: 1px solid var(--border);
                    color: var(--text-secondary);
                    font-size: 0.85rem;
                    font-weight: 600;
                }

                .day-column {
                    display: grid;
                    grid-template-rows: repeat(9, var(--slot-height));
                    background: var(--bg);
                    position: relative;
                }

                .cell {
                    border-bottom: 1px solid var(--border);
                    border-right: 1px solid var(--border);
                    position: relative;
                    padding: 8px;
                    transition: background 0.2s;
                }

                .cell:hover {
                    background: rgba(255, 255, 255, 0.02);
                }

                /* Session Card Styling */
                .session {
                    background: rgba(59, 130, 246, 0.15);
                    border-left: 4px solid var(--primary);
                    border-radius: 6px;
                    padding: 10px;
                    height: 100%;
                    display: flex;
                    flex-direction: column;
                    justify-content: space-between;
                    transition: transform 0.2s, box-shadow 0.2s;
                    cursor: pointer;
                    overflow: hidden;
                    position: relative; /* For absolute tag */
                } 

                /* ... skipped ... */

                .tag {
                    position: absolute;
                    top: 8px;
                    right: 8px;
                    background: rgba(255,255,255,0.15);
                    padding: 2px 8px;
                    border-radius: 12px;
                    font-size: 0.65em;
                    font-weight: 600;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                }

                /* Tag specific colors */
                .is-lecture .tag { background: #f472b6; color: #fff; }
                .is-tutorial .tag { background: #34d399; color: #013220; }
                .is-lab .tag { background: #fbbf24; color: #451a03; }

            </style>
        </head>
        <body>
            <h1>University Schedule</h1>
            
            <div class="timetable-container">
                <!-- Header Row -->
                <div class="header">Time</div>
                <div class="header">Monday</div>
                <div class="header">Tuesday</div>
                <div class="header">Wednesday</div>
                <div class="header">Thursday</div>
                <div class="header">Friday</div>

                <!-- Time Labels -->
                <div class="time-column">
                    <div class="time-slot">08:30</div>
                    <div class="time-slot">09:30</div>
                    <div class="time-slot">10:30</div>
                    <div class="time-slot">11:30</div>
                    <div class="time-slot">12:30</div>
                    <div class="time-slot">13:30</div>
                    <div class="time-slot">14:30</div>
                    <div class="time-slot">15:30</div>
                    <div class="time-slot">16:30</div>
                </div>

                <!-- Days -->
        """
        
        # Grid logic:
        # We need 5 columns (Mon-Fri).
        # Inside each column, 9 rows corresponding to 08:30 -> 16:30 starts.
        # We need to map time strings to row indices.
        
        time_map = {
            "08:30": 0, "09:30": 1, "10:30": 2, "11:30": 3,
            "12:30": 4, "13:30": 5, "14:30": 6, "15:30": 7, "16:30": 8
        }

        # Organize data: day -> row -> session
        grid_data = {d: {r: None for r in range(9)} for d in range(5)}
        
        for session_id, details in solution.items():
            day = details['day']
            time_str = details['time']
            row = time_map.get(time_str)
            
            if row is not None:
                grid_data[day][row] = (session_id, details)

        for day in range(5):
            html += '<div class="day-column">'
            for row in range(9):
                html += '<div class="cell">'
                
                data = grid_data[day][row]
                if data:
                    session_id, details = data
                    session = sessions_map.get(session_id)
                    
                    subject = session.subject if session else session_id
                    type_str = session.type.value if session else "???"
                    room = details['room']
                    group = session.group.id if session else "???"
                    prof = session.professor.name if session else "???"
                    
                    html += f"""
                    <div class="session is-{type_str}">
                        <div class="session-title">{subject}</div>
                        <div class="session-meta">
                            <span class="session-room">📍 {room}</span>
                            <span>👨‍🏫 {prof}</span>
                            <span>👥 {group}</span>
                        </div>
                        <div class="tag">{type_str}</div>
                    </div>
                    """
                
                html += '</div>'
            html += '</div>'

        html += """
            </div>
        </body>
        </html>
        """

        with open(self.output_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"HTML Timetable generated at {self.output_path}")
