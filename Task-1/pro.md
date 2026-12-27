# Project Implementation Guide: Intelligent Maintenance Agent (Agentic AI + SQL)

## 1. Objective & Requirements
Build a simplified AI agent that processes natural language maintenance complaints for industrial equipment.

### Core Functional Requirements
1. **Natural Language Input:** Accept unstructured maintenance complaints from users via CLI or API.
2. **Issue Classification:** Categorize the complaint into one of four strictly enforced labels:
   -
   - `Sensor`
\`
3. **Priority Assignment:** Evaluate severity and assign one of three urgency levels:
   - `Low`
   - `Medium`
   - `High`
4. **Structured Output:** Return a validated JSON object containing the classification, priority, reasoning, and timestamp.
5. **SQL Persistence:** Store every processed complaint record in a relational SQL database (`SQLite`).

---

## 2. System Architecture & Data Flow

```text
+-------------------+      +------------------------+      +-----------------------+
|  User Input (CLI) | ---> |  LangChain Prompt +    | ---> |  Pydantic Schema      |
|  "Sensor dead"    |      |  LLM (gpt-4o-mini)     |      |  Validation (Literal) |
+-------------------+      +------------------------+      +-----------------------+
                                                                      |
                                                                      v
+-------------------+      +------------------------+      +-----------------------+
|  SQLite Database  | <--- |  Database Handler      | <--- |  Structured JSON      |
|  (maintenance.db) |      |  (INSERT & COMMIT)     |      |  Serialization        |
+-------------------+      +------------------------+      +-----------------------+
```

---

## 3. Project Directory Structure

Organize the project into clean, single-responsibility modules:

```text
task-1-maintenance-agent/
├── main.py                  # Application entry point & CLI loop
├── classifier.py            # LLM initialization & LangChain pipeline
├── prompt.py                # System instructions & few-shot guidance
├── models.py                # Pydantic data schemas & strict validation
├── database.py              # SQLite connection, table setup, and CRUD queries
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables (API keys - excluded from Git)
├── .gitignore               # Files/folders ignored by Git
├── database/
│   └── maintenance.db       # Auto-generated SQLite database file
└── sample_outputs/
    └── sample_output.json   # Sample validated JSON outputs for evaluation
```

---

## 4. Step-by-Step Build Instructions

### Step 1: Environment Setup
Create an isolated virtual environment and install the required packages.

```bash
# Create and navigate to project folder
mkdir task-1-maintenance-agent && cd task-1-maintenance-agent

# Create and activate virtual environment
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Install dependencies
pip install langchain-openai langchain-core pydantic python-dotenv
```

Create a `.env` file in the root directory:
```env
OPENAI_API_KEY=your_api_key_here
```

---

### Step 2: Define Data Schemas & Validation (`models.py`)
Use `Pydantic` with `Literal` types to guarantee the LLM cannot hallucinate invalid categories or priority levels.

```python
from typing import Literal
from pydantic import BaseModel, Field

class MaintenanceClassification(BaseModel):
    category: Literal["Electrical", "Mechanical", "Sensor", "Unknown"] = Field(
        description="The technical category of the maintenance issue."
    )
    priority: Literal["Low", "Medium", "High"] = Field(
        description="Urgency level based on safety risk, downtime, and operational impact."
    )
    reasoning: str = Field(
        description="Brief 1-sentence justification for the chosen category and priority."
    )

class ComplaintRecord(BaseModel):
    complaint: str
    category: Literal["Electrical", "Mechanical", "Sensor", "Unknown"]
    priority: Literal["Low", "Medium", "High"]
    reasoning: str
    created_at: str
```

---

### Step 3: Engineer the System Prompt (`prompt.py`)
Provide clear boundary definitions for every category—especially `Sensor` vs. `Electrical`/`Mechanical`—and instruct the model to default to `Unknown` when details are insufficient.

```python
from langchain_core.prompts import ChatPromptTemplate

SYSTEM_PROMPT = """You are an expert industrial maintenance triage assistant.
Analyze the employee's equipment complaint and classify it accurately.

### Allowed Categories:
- Sensor: Faulty readings, unresponsive gauges, calibration drift, missing telemetry, broken probes.
- Electrical: Wiring damage, power loss, short circuits, tripped breakers, motor overheating/burning smells.
- Mechanical: Belts, rollers, bearings, gears, physical jams, structural wear, unusual mechanical noises.
- Unknown: Vague complaints lacking enough technical detail to determine the fault type.

### Allowed Priority Levels:
- High: Equipment has completely stopped, immediate safety/fire/electrical hazard, or severe overheating.
- Medium: Machine is operating with degraded efficiency, abnormal noise, or faulty/missing sensor readings.
- Low: Minor cosmetic issues, routine checks, or non-critical maintenance requests.

Rule: If a complaint is ambiguous, classify the category as 'Unknown' rather than guessing."""

classification_prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "Maintenance Complaint: {complaint}")
])
```

---

### Step 4: Implement the AI Classifier (`classifier.py`)
Bind the Pydantic schema directly to the LLM using `.with_structured_output()` and set `temperature=0` for deterministic responses.

```python
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from models import MaintenanceClassification
from prompt import classification_prompt

load_dotenv()

def analyze_complaint(complaint_text: str) -> MaintenanceClassification:
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY not found in environment variables.")

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    structured_llm = llm.with_structured_output(MaintenanceClassification)
    chain = classification_prompt | structured_llm

    return chain.invoke({"complaint": complaint_text})
```

---

### Step 5: Build the SQLite Database Layer (`database.py`)
Use Python's built-in `sqlite3` module with parameterized queries (`?`) to prevent SQL injection and persist records reliably.

```python
import sqlite3
from pathlib import Path
from models import ComplaintRecord

DB_DIR = Path("database")
DB_PATH = DB_DIR / "maintenance.db"

def get_connection() -> sqlite3.Connection:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db() -> None:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS maintenance_complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                complaint TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                reasoning TEXT,
                created_at DATETIME NOT NULL
            )
        """)
        conn.commit()

def save_complaint(record: ComplaintRecord) -> int:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO maintenance_complaints (complaint, category, priority, reasoning, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            record.complaint,
            record.category,
            record.priority,
            record.reasoning,
            record.created_at
        ))
        conn.commit()
        return cursor.lastrowid

def fetch_all_complaints() -> list[tuple]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, complaint, category, priority, created_at FROM maintenance_complaints")
        return cursor.fetchall()
```

---

### Step 6: Connect Everything in the Entry Point (`main.py`)
Orchestrate user input, classification, JSON serialization, and database storage.

```python
import json
from datetime import datetime, timezone
from pathlib import Path
from classifier import analyze_complaint
from database import init_db, save_complaint, fetch_all_complaints
from models import ComplaintRecord

def log_sample_output(data: dict) -> None:
    out_dir = Path("sample_outputs")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "sample_output.json"

    records = []
    if out_file.exists():
        try:
            records = json.loads(out_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            records = []

    records.append(data)
    out_file.write_text(json.dumps(records, indent=4), encoding="utf-8")

def main():
    init_db()
    print("=== OpsFlo Intelligent Maintenance Agent ===")
    print("Commands: Enter a complaint | 'history' to view DB | 'exit' to quit\n")

    while True:
        complaint = input("Enter maintenance complaint: ").strip()

        if not complaint:
            print("Error: Complaint cannot be empty.\n")
            continue
        if complaint.lower() == "exit":
            break
        if complaint.lower() == "history":
            rows = fetch_all_complaints()
            print(f"\n--- Database Records ({len(rows)}) ---")
            for r in rows:
                print(f"ID {r[0]} | [{r[3]}] {r[2]}: {r[1]} ({r[4]})")
            print()
            continue

        try:
            analysis = analyze_complaint(complaint)
            record = ComplaintRecord(
                complaint=complaint,
                category=analysis.category,
                priority=analysis.priority,
                reasoning=analysis.reasoning,
                created_at=datetime.now(timezone.utc).isoformat()
            )

            output_json = record.model_dump()
            print("\nStructured JSON Output:")
            print(json.dumps(output_json, indent=4))

            row_id = save_complaint(record)
            log_sample_output(output_json)
            print(f"Saved to SQLite database (Record ID: {row_id}).\n")

        except Exception as e:
            print(f"Processing failed: {e}\n")

if __name__ == "__main__":
    main()
```

---

## 5. Verification & Test Matrix

Run the application (`python main.py`) and verify these core scenarios:

| Test Complaint | Expected Category | Expected Priority |
| :--- | :--- | :--- |
| `"Temperature sensor is not displaying readings."` | `Sensor` | `Medium` |
| `"Pressure gauge calibration is drifting on Line 2."` | `Sensor` | `Medium` |
| `"The motor is overheating and producing a burning smell."` | `Electrical` | `High` |
| `"The conveyor belt is making a minor squeaking noise."` | `Mechanical` | `Low` |
| `"Something is wrong with the machine."` | `Unknown` | `Low` or `Medium` |

### Sample JSON Output
```json
{
    "complaint": "Temperature sensor is not displaying readings.",
    "category": "Sensor",
    "priority": "Medium",
    "reasoning": "The temperature sensor is unresponsive, affecting monitoring without causing an immediate safety stop.",
    "created_at": "2026-12-25T07:50:00.123456+00:00"
}
```

---

## 6. Assumptions, Trade-offs & Production Upgrades
- **Assumptions:** Complaints arrive in English, fit within the four predefined categories, and single-user local persistence (`SQLite`) is sufficient for evaluation.
- **Trade-offs:** Used LLM structured outputs instead of regex/keyword rules to handle diverse phrasing accurately, trading slight API latency for high classification precision.
- **Production Upgrades:**
  - Replace `SQLite` with `PostgreSQL` for concurrent multi-user writes.
  - Wrap the agent in a `FastAPI` REST service with API key authentication.
  - Trigger automated technician dispatch alerts (Slack/Email) whenever `priority == "High"`.
