import math
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator


class PredictRequest(BaseModel):
    exam_1: float = Field(..., description="Exam 1 score, between 0 and 100")
    exam_2: float = Field(..., description="Exam 2 score, between 0 and 100")
    exam_3: float = Field(..., description="Exam 3 score, between 0 and 100")

    @field_validator("exam_1", "exam_2", "exam_3")
    @classmethod
    def validate_mark(cls, value: float, info) -> float:
        field_name = info.field_name
        if not math.isfinite(value):
            raise ValueError(f"{field_name} must be a finite numeric value (NaN and Infinity are not permitted).")
        if value < 0.0 or value > 100.0:
            raise ValueError(f"{field_name} must be between 0.0 and 100.0 inclusive. Received: {value}")
        return float(value)


class PredictResponse(BaseModel):
    exam_1: float
    exam_2: float
    exam_3: float
    raw_prediction: float
    display_prediction: float
    status: str = "success"


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    model_ready: bool
    metrics: Dict[str, float] = Field(default_factory=dict)
    parameters: Dict[str, Any] = Field(default_factory=dict)
    dataset_info: Dict[str, Any] = Field(default_factory=dict)
    training_error: Optional[str] = None
