import json
import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from app.models import AcademicData

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


class Database:
    def __init__(self, path: Path):
        self.path = path

    @contextmanager
    def connect(self):
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("PRAGMA foreign_keys = ON")
            yield connection

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as connection:
            connection.executescript("""
                CREATE TABLE IF NOT EXISTS datasets (
                    id INTEGER PRIMARY KEY, payload TEXT NOT NULL UNIQUE
                );
                CREATE TABLE IF NOT EXISTS active_dataset (
                    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
                    dataset_id INTEGER NOT NULL REFERENCES datasets(id)
                );
                CREATE TABLE IF NOT EXISTS timetables (
                    id INTEGER PRIMARY KEY, dataset_id INTEGER NOT NULL REFERENCES datasets(id),
                    result TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS timetable_dataset ON timetables(dataset_id, id);
            """)

    def load(self, data: AcademicData, *, initialize_only=False):
        with self.connect() as connection:
            payload = data.model_dump_json()
            connection.execute("INSERT OR IGNORE INTO datasets (payload) VALUES (?)", (payload,))
            dataset_id = connection.execute("SELECT id FROM datasets WHERE payload = ?", (payload,)).fetchone()[0]
            if initialize_only:
                connection.execute("INSERT OR IGNORE INTO active_dataset VALUES (1, ?)", (dataset_id,))
            else:
                connection.execute("""
                    INSERT INTO active_dataset VALUES (1, ?)
                    ON CONFLICT(singleton) DO UPDATE SET dataset_id = excluded.dataset_id
                """, (dataset_id,))
        return dataset_id

    def workspace(self):
        with self.connect() as connection:
            row = connection.execute("""
                SELECT d.id, d.payload, t.id, t.result, t.created_at
                FROM active_dataset a JOIN datasets d ON d.id = a.dataset_id
                LEFT JOIN timetables t ON t.id = (
                    SELECT id FROM timetables WHERE dataset_id = d.id ORDER BY id DESC LIMIT 1
                )
                WHERE a.singleton = 1
            """).fetchone()
        dataset_id, payload, timetable_id, result, created_at = row
        timetable = None if result is None else {
            **json.loads(result), "id": timetable_id, "created_at": created_at,
        }
        return {"dataset_id": dataset_id, "dataset": json.loads(payload), "timetable": timetable}

    def save(self, dataset_id, result):
        with self.connect() as connection:
            row = connection.execute("""
                INSERT INTO timetables (dataset_id, result) VALUES (?, ?) RETURNING id, created_at
            """, (dataset_id, json.dumps(result))).fetchone()
        return {**result, "id": row[0], "created_at": row[1]}


def default_database():
    return Database(Path(os.environ.get("SLOTROOM_DB", DATA_DIR / "slotroom.sqlite3")))
