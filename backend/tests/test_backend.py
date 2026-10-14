import unittest
import math
from pathlib import Path
import tempfile
import numpy as np
import pandas as pd
from pydantic import ValidationError

from app.ml import ModelManager, resolve_data_paths
from app.schemas import PredictRequest, PredictResponse, HealthResponse
from app.main import app, health_check, predict_score


class TestScorePilotBackend(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Initialize and train model from genuine CSVs
        train_path, test_path = resolve_data_paths()
        cls.train_path = train_path
        cls.test_path = test_path
        from app.ml import model_manager
        cls.manager = model_manager
        cls.train_success = cls.manager.train(train_path, test_path)

    def test_01_successful_model_training(self):
        """1. Verify successful model training from the supplied CSV."""
        self.assertTrue(self.train_success, "Model training failed on genuine datasets.")
        self.assertTrue(self.manager.is_trained)
        self.assertIsNotNone(self.manager.model)
        self.assertIsNone(self.manager.training_error)
        self.assertEqual(self.manager.dataset_info["train_rows"], 750)
        self.assertEqual(self.manager.dataset_info["test_rows"], 229)

    def test_02_health_endpoint_response(self):
        """2. Verify health endpoint response and structure."""
        import asyncio
        health: HealthResponse = asyncio.run(health_check())
        self.assertEqual(health.status, "ok")
        self.assertTrue(health.model_loaded)
        self.assertTrue(health.model_ready)
        self.assertIn("mae", health.metrics)
        self.assertIn("rmse", health.metrics)
        self.assertIn("r2", health.metrics)
        self.assertIn("intercept", health.parameters)
        self.assertIn("coefficients", health.parameters)

    def test_03_valid_prediction(self):
        """3. Valid prediction using trained model."""
        import asyncio
        req = PredictRequest(exam_1=80.0, exam_2=85.0, exam_3=90.0)
        res: PredictResponse = asyncio.run(predict_score(req))
        self.assertEqual(res.status, "success")
        self.assertEqual(res.exam_1, 80.0)
        self.assertEqual(res.exam_2, 85.0)
        self.assertEqual(res.exam_3, 90.0)
        self.assertIsInstance(res.raw_prediction, float)
        self.assertIsInstance(res.display_prediction, float)
        self.assertGreater(res.display_prediction, 0.0)
        self.assertLessEqual(res.display_prediction, 100.0)

    def test_04_missing_input_fields(self):
        """4. Reject missing input fields."""
        with self.assertRaises(ValidationError) as ctx:
            PredictRequest(exam_1=80.0, exam_2=85.0) # exam_3 missing
        self.assertIn("exam_3", str(ctx.exception))

    def test_05_marks_below_zero(self):
        """5. Reject marks below 0."""
        with self.assertRaises(ValidationError) as ctx:
            PredictRequest(exam_1=-5.0, exam_2=85.0, exam_3=90.0)
        self.assertIn("between 0.0 and 100.0", str(ctx.exception))

    def test_06_marks_above_hundred(self):
        """6. Reject marks above 100."""
        with self.assertRaises(ValidationError) as ctx:
            PredictRequest(exam_1=80.0, exam_2=105.0, exam_3=90.0)
        self.assertIn("between 0.0 and 100.0", str(ctx.exception))

    def test_07_invalid_numeric_input(self):
        """7. Reject non-numeric input string."""
        with self.assertRaises(ValidationError) as ctx:
            PredictRequest(exam_1="invalid", exam_2=85.0, exam_3=90.0) # type: ignore
        self.assertTrue("valid number" in str(ctx.exception).lower() or "float" in str(ctx.exception).lower())

    def test_08_non_finite_numeric_input(self):
        """8. Reject non-finite numeric input (NaN and Infinity)."""
        with self.assertRaises(ValidationError) as ctx:
            PredictRequest(exam_1=float('nan'), exam_2=85.0, exam_3=90.0)
        self.assertIn("finite numeric value", str(ctx.exception))

        with self.assertRaises(ValidationError) as ctx:
            PredictRequest(exam_1=80.0, exam_2=float('inf'), exam_3=90.0)
        self.assertIn("finite numeric value", str(ctx.exception))

    def test_09_model_unavailable_behavior(self):
        """9. Model-unavailable behavior when model is not trained."""
        import asyncio
        from fastapi import HTTPException
        untrained_manager = ModelManager()
        self.assertFalse(untrained_manager.is_trained)
        with self.assertRaises(RuntimeError):
            untrained_manager.predict(80.0, 80.0, 80.0)

    def test_10_missing_or_malformed_dataset_behavior(self):
        """10. Missing or malformed dataset behavior."""
        broken_manager = ModelManager()
        fake_path = Path("non_existent_train.csv")
        success = broken_manager.train(train_path=fake_path, test_path=self.test_path)
        self.assertFalse(success)
        self.assertFalse(broken_manager.is_trained)
        self.assertIn("not found", broken_manager.training_error)

    def test_11_evaluation_metrics_computed_from_real_data(self):
        """11. Evaluation metrics computed from real held-out data."""
        metrics = self.manager.metrics
        self.assertIn("mae", metrics)
        self.assertIn("rmse", metrics)
        self.assertIn("r2", metrics)
        # Verify measured metrics match the true dataset calculation
        self.assertAlmostEqual(metrics["mae"], 5.4939, places=2)
        self.assertAlmostEqual(metrics["rmse"], 7.0856, places=2)
        self.assertAlmostEqual(metrics["r2"], 0.7145, places=2)

    def test_12_correct_raw_and_display_prediction_separation(self):
        """12. Correct raw vs display prediction separation and boundary clipping."""
        # For a student with perfect marks (100, 100, 100), raw linear prediction exceeds 100 (~101.41)
        raw_pred, display_pred = self.manager.predict(100.0, 100.0, 100.0)
        self.assertGreater(raw_pred, 100.0)
        self.assertEqual(display_pred, 100.0, "Display prediction must be capped at 100.0")

        # For a student with zero marks (0, 0, 0), raw linear prediction is below 0 (~ -3.82)
        raw_zero, display_zero = self.manager.predict(0.0, 0.0, 0.0)
        self.assertLess(raw_zero, 0.0)
        self.assertEqual(display_zero, 0.0, "Display prediction must be floored at 0.0")

        # Rounding check: display prediction must be rounded to exactly 1 decimal place
        self.assertEqual(display_pred, round(display_pred, 1))

    def test_13_allowed_origins_configuration(self):
        """13. Verify CORS allowed origins resolution and FRONTEND_ORIGINS parsing."""
        import os
        from app.main import get_allowed_origins, DEFAULT_ORIGINS

        # Test default without env var
        old_val = os.environ.get("FRONTEND_ORIGINS")
        try:
            if "FRONTEND_ORIGINS" in os.environ:
                del os.environ["FRONTEND_ORIGINS"]
            origins = get_allowed_origins()
            for o in DEFAULT_ORIGINS:
                self.assertIn(o, origins)

            # Test with custom FRONTEND_ORIGINS containing spaces, trailing slashes, and duplicate
            os.environ["FRONTEND_ORIGINS"] = " https://scorepilot.vercel.app/ , http://localhost:5173 , https://preview.vercel.app "
            parsed = get_allowed_origins()
            self.assertIn("https://scorepilot.vercel.app", parsed)
            self.assertIn("https://preview.vercel.app", parsed)
            # Ensure trailing slash was removed
            self.assertNotIn("https://scorepilot.vercel.app/", parsed)
            # Ensure no duplicates
            self.assertEqual(parsed.count("http://localhost:5173"), 1)
        finally:
            if old_val is not None:
                os.environ["FRONTEND_ORIGINS"] = old_val
            elif "FRONTEND_ORIGINS" in os.environ:
                del os.environ["FRONTEND_ORIGINS"]


if __name__ == "__main__":
    unittest.main()
