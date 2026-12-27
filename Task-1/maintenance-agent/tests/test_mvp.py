import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database import fetch_all_complaints, init_db
from main import process_complaint
from models import ComplaintRecord, MaintenanceClassification
from classifier import analyze_complaint
from pydantic import ValidationError


class ModelTests(unittest.TestCase):
    def test_rejects_category_outside_allowed_labels(self) -> None:
        with self.assertRaises(ValidationError):
            MaintenanceClassification(
                category="Hydraulic",
                priority="High",
                reasoning="A test category.",
            )


class GeminiClassifierTests(unittest.TestCase):
    def test_uses_existing_gemini_api_setting_without_network_request(self) -> None:
        expected = MaintenanceClassification(
            category="Sensor",
            priority="Medium",
            reasoning="A missing reading indicates a sensor issue.",
        )
        with (
            patch("classifier.load_dotenv"),
            patch("classifier.classification_prompt") as prompt,
            patch("classifier.ChatGoogleGenerativeAI") as model_factory,
            patch.dict(os.environ, {"gemini_api": "test-key"}, clear=True),
        ):
            model = model_factory.return_value
            structured_model = model.with_structured_output.return_value
            prompt.__or__.return_value.invoke.return_value = expected

            result = analyze_complaint("Sensor is not showing readings.")

        model_factory.assert_called_once_with(
            model="gemini-3.5-flash-lite",
            temperature=0,
            google_api_key="test-key",
        )
        prompt.__or__.assert_called_once_with(structured_model)
        self.assertIs(result, expected)


class WorkflowTests(unittest.TestCase):
    def test_classification_is_validated_and_saved_as_json_and_sqlite(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            db_path = directory / "maintenance.db"
            output_path = directory / "sample_output.json"
            init_db(db_path)

            classification = MaintenanceClassification(
                category="Sensor",
                priority="Medium",
                reasoning="The missing reading indicates a sensor issue without an immediate stop.",
            )
            with patch("main.analyze_complaint", return_value=classification):
                record, record_id = process_complaint(
                    " Temperature sensor is not displaying readings. ",
                    db_path=db_path,
                    output_path=output_path,
                )

            self.assertEqual(record_id, 1)
            self.assertEqual(record.complaint, "Temperature sensor is not displaying readings.")
            self.assertIsNotNone(record.created_at.tzinfo)

            saved_rows = fetch_all_complaints(db_path)
            self.assertEqual(saved_rows[0][2:4], ("Sensor", "Medium"))
            self.assertEqual(saved_rows[0][1], record.complaint)

            output = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(output[0]["category"], "Sensor")
            self.assertEqual(output[0]["priority"], "Medium")

    def test_complaint_record_requires_timestamp(self) -> None:
        with self.assertRaises(ValidationError):
            ComplaintRecord(
                complaint="Conveyor has stopped.",
                category="Mechanical",
                priority="High",
                reasoning="The equipment has stopped.",
            )


if __name__ == "__main__":
    unittest.main()
