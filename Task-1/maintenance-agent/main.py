import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from google.api_core.exceptions import GoogleAPIError
from langchain_google_genai.chat_models import ChatGoogleGenerativeAIError

from classifier import analyze_complaint
from database import DB_PATH, fetch_all_complaints, init_db, save_complaint
from models import ComplaintRecord


PROJECT_DIR = Path(__file__).resolve().parent
SAMPLE_OUTPUT_PATH = PROJECT_DIR / "sample_outputs" / "sample_output.json"


def log_sample_output(data: dict[str, Any], output_path: Path = SAMPLE_OUTPUT_PATH) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    records = json.loads(output_path.read_text(encoding="utf-8")) if output_path.exists() else []
    if not isinstance(records, list):
        raise ValueError(f"{output_path} must contain a JSON array.")
    records.append(data)
    output_path.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")


def process_complaint(
    complaint: str,
    db_path: Path = DB_PATH,
    output_path: Path = SAMPLE_OUTPUT_PATH,
) -> tuple[ComplaintRecord, int]:
    analysis = analyze_complaint(complaint)
    record = ComplaintRecord(
        complaint=complaint.strip(),
        category=analysis.category,
        priority=analysis.priority,
        reasoning=analysis.reasoning,
        created_at=datetime.now(timezone.utc),
    )
    record_id = save_complaint(record, db_path)
    log_sample_output(record.model_dump(mode="json"), output_path)
    return record, record_id


def show_history(db_path: Path = DB_PATH) -> None:
    rows = fetch_all_complaints(db_path)
    print(f"\n--- Saved complaints ({len(rows)}) ---")
    for row_id, complaint, category, priority, reasoning, created_at in rows:
        print(f"#{row_id} [{priority}] {category}: {complaint} ({created_at})")
        print(f"  Reason: {reasoning}")
    print()


def main() -> None:
    init_db()
    print("=== OpsFlo Maintenance Triage ===")
    print("Enter a complaint, 'history' to view saved records, or 'exit' to quit.\n")

    while True:
        complaint = input("Complaint: ").strip()
        if complaint.lower() == "exit":
            break
        if complaint.lower() == "history":
            show_history()
            continue
        if not complaint:
            print("Complaint cannot be empty.\n")
            continue

        try:
            record, record_id = process_complaint(complaint)
        except (
            ChatGoogleGenerativeAIError,
            GoogleAPIError,
            OSError,
            sqlite3.Error,
            ValueError,
        ) as error:
            print(f"Processing failed: {error}\n")
            continue

        print("\nStructured JSON:")
        print(json.dumps(record.model_dump(mode="json"), indent=2))
        print(f"Saved to SQLite (record #{record_id}).\n")


if __name__ == "__main__":
    main()