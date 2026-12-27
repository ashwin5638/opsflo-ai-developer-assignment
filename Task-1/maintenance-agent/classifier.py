import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from models import MaintenanceClassification
from prompt import classification_prompt


def analyze_complaint(complaint_text: str) -> MaintenanceClassification:
    complaint = complaint_text.strip()
    if not complaint:
        raise ValueError("Complaint cannot be empty.")

    load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")
    api_key = (
        os.getenv("GOOGLE_API_KEY")
        or os.getenv("GEMINI_API_KEY")
        or os.getenv("gemini_api")
    )
    if not api_key:
        raise ValueError(
            "Gemini API key is missing. Set GOOGLE_API_KEY or GEMINI_API_KEY "
            "(or keep the existing gemini_api setting) in maintenance-agent/.env."
        )

    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        temperature=0,
        google_api_key=api_key,
    )
    structured_model = model.with_structured_output(MaintenanceClassification)
    chain = classification_prompt | structured_model
    return chain.invoke({"complaint": complaint})