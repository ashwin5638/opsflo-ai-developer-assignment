# OpsFlo AI Developer Assignment

This repository contains two independent Python projects completed for the OpsFlo AI developer assignment.

## Tasks

### Task 1: Intelligent Maintenance Triage

Located in [`Task-1/maintenance-agent/`](Task-1/maintenance-agent/). This command-line application classifies industrial maintenance complaints by category and priority, validates the result, saves records to SQLite, and writes sample JSON output.

See the [Task 1 README](Task-1/readme.md) for setup, usage, and test instructions.

### Task 2: Maintenance RAG Assistant

Located in [`Task-2/rag-assistant/`](Task-2/rag-assistant/). This command-line Retrieval-Augmented Generation (RAG) application answers maintenance questions using local documents and a vector store. Gemini can be configured for embeddings and answers; the project also supports a built-in fallback when no API key is configured.

See the [Task 2 README](Task-2/rag-assistant/README.md) for setup and usage instructions.

## Project structure

```text
opsflo-ai-developer-assignment/
├── README.md
├── Task-1/
│   ├── readme.md
│   ├── documentation/
│   └── maintenance-agent/
│       ├── main.py
│       ├── classifier.py
│       ├── prompt.py
│       ├── models.py
│       ├── database.py
│       ├── requirements.txt
│       ├── tests/
│       ├── sample_inputs/
│       ├── sample_outputs/
│       └── database/
└── Task-2/
    └── rag-assistant/
        ├── main.py
        ├── document_loader.py
        ├── chunking.py
        ├── embeddings.py
        ├── vector_store.py
        ├── retriever.py
        ├── llm_handler.py
        ├── requirements.txt
        ├── documents/
        ├── sample_inputs/
        ├── documentation/
        └── logs/
```

Each task has its own dependencies and setup instructions. Run commands from that task's project directory.

## Environment variables

Create a local `.env` file from the task's `.env.example` when needed, and add your API key there. Do not commit `.env` files or real credentials; use the examples with placeholder values when sharing configuration.
