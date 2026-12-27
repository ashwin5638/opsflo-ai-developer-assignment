# OpsFlo Intelligent Maintenance Triage



## What happens

1. `main.py` reads a complaint from the CLI.
2. `classifier.py` sends it to Gemini (`gemini-3.5-flash-lite`) using the rules in `prompt.py`.
3. `models.py` validates the model response against fixed category and priority labels.
4. `database.py` stores the complaint and result in `maintenance-agent/database/maintenance.db`.
5. The JSON result is printed and appended to `maintenance-agent/sample_outputs/sample_output.json`.

Categories: `Electrical`, `Mechanical`, `Sensor`, `Unknown`.  
Priorities: `Low`, `Medium`, `High`.

## Run it

From the project directory:

```powershell
cd maintenance-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Edit or create `.env` and add your Gemini API key as `GOOGLE_API_KEY=...`.
`GEMINI_API_KEY=...` and the existing `gemini_api=...` setting are also accepted.
Use `.env.example` as a template;
don't replace an existing `.env` if it already contains your key. Then run:

```powershell
python main.py
```

Type a complaint, `history`, or `exit`. The application reports a clear error if
the API key is missing or the model/database request fails.

## Test

```powershell
python -m unittest discover -s tests -v
```

Tests use a stubbed classifier, so they do not call the Gemini API.

