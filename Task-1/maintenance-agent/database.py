import sqlite3
from contextlib import closing
from pathlib import Path

from models import ComplaintRecord


PROJECT_DIR = Path(__file__).resolve().parent
DB_PATH = PROJECT_DIR / "database" / "maintenance.db"


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(db_path)


def init_db(db_path: Path = DB_PATH) -> None:
    with closing(get_connection(db_path)) as connection:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS maintenance_complaints (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    complaint TEXT NOT NULL,
                    category TEXT NOT NULL CHECK (
                        category IN ('Electrical', 'Mechanical', 'Sensor', 'Unknown')
                    ),
                    priority TEXT NOT NULL CHECK (
                        priority IN ('Low', 'Medium', 'High')
                    ),
                    reasoning TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )


def save_complaint(record: ComplaintRecord, db_path: Path = DB_PATH) -> int:
    with closing(get_connection(db_path)) as connection:
        with connection:
            cursor = connection.execute(
                """
                INSERT INTO maintenance_complaints
                    (complaint, category, priority, reasoning, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    record.complaint,
                    record.category,
                    record.priority,
                    record.reasoning,
                    record.created_at.isoformat(),
                ),
            )
            return cursor.lastrowid


def fetch_all_complaints(
    db_path: Path = DB_PATH,
) -> list[tuple[int, str, str, str, str, str]]:
    with closing(get_connection(db_path)) as connection:
        return connection.execute(
            """
            SELECT id, complaint, category, priority, reasoning, created_at
            FROM maintenance_complaints
            ORDER BY id
            """
        ).fetchall()