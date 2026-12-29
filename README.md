# SlotRoom 

SlotRoom schedules an academic week for multiple departments using OR-Tools CP-SAT. The built-in dataset models Computer Science and Electronics & Communication, with four student batches and shared instructors.

## Local setup

Use Python 3.13 and Node.js 20.19+ or 22.12+. Run these commands from the project root in PowerShell.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
npm.cmd --prefix frontend ci
```

Start the backend and frontend in separate terminals.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend
```

```powershell
npm.cmd --prefix frontend run dev
```

Open http://127.0.0.1:5173. The sample dataset is ready on first launch. Select **Generate Timetable**, then use the department and batch filters. **Load Sample Data** switches back to the sample after loading another dataset. The SQLite file lives at `data/slotroom.sqlite3` by default.

To load a custom dataset, send JSON in the shape of `data/sample_data.json` to `PUT /api/dataset`. A faculty member's omitted or null availability means all periods. An empty list means unavailable for the whole week. Periods are ordered by start time, and consecutive periods must share a boundary.

```powershell
.\.venv\Scripts\python.exe -m pytest backend
npm.cmd --prefix frontend run build
```
