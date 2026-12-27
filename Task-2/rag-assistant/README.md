# OpsFlo Maintenance RAG Assistant

A small Retrieval-Augmented Generation (RAG) project that answers maintenance questions using three local text documents.

## Setup

```powershell
cd rag-assistant
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Add a Gemini API key to `.env` to enable Gemini embeddings and answers:

```text
GEMINI_API_KEY=your_key_here
```

Without a key, the project uses a built-in hash embedding and returns the retrieved context directly. It still demonstrates retrieval and refusal behavior without an external service.

Each embedding type uses its own ChromaDB collection. If you switch between hash embeddings and Gemini, the project creates and indexes a separate collection automatically.

## Run

```powershell
python main.py
```

Example questions:

- What should I do if the conveyor belt starts vibrating?
- What safety steps are required before repairing a motor?
- How often should drive bearings be lubricated?
- Who invented the telephone?

Retrieved chunks and the answer are printed in the terminal. Every interaction is written to `logs/retrieval_logs.json`.
