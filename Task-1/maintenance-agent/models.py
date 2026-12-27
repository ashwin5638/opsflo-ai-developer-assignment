from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


Category = Literal["Electrical", "Mechanical", "Sensor", "Unknown"]
Priority = Literal["Low", "Medium", "High"]


class MaintenanceClassification(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    category: Category
    priority: Priority
    reasoning: str = Field(min_length=1)


class ComplaintRecord(BaseModel):
    complaint: str = Field(min_length=1)
    category: Category
    priority: Priority
    reasoning: str = Field(min_length=1)
    created_at: datetime