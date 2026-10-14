import os
import logging
from pathlib import Path
from typing import Dict, Any, Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

logger = logging.getLogger("scorepilot.ml")

FEATURE_COLUMNS = ["exam_1", "exam_2", "exam_3"]
TRAIN_TARGET_COLUMN = "true_final_score"
TEST_TARGET_COLUMN = "final_score"


def resolve_data_paths(base_dir: Optional[Path] = None) -> Tuple[Path, Path]:
    """
    Robustly resolves train.csv and test.csv paths regardless of current working directory.
    """
    if base_dir is None:
        # File is at backend/app/ml.py -> parent.parent.parent is project root
        base_dir = Path(__file__).resolve().parent.parent.parent
    
    train_path = base_dir / "data" / "train.csv"
    test_path = base_dir / "data" / "test.csv"
    
    if not train_path.exists() or not test_path.exists():
        # Fallback: check relative to cwd
        cwd = Path.cwd()
        cand_train = cwd / "data" / "train.csv"
        cand_test = cwd / "data" / "test.csv"
        if cand_train.exists() and cand_test.exists():
            return cand_train, cand_test
            
        cand_train_up = cwd.parent / "data" / "train.csv"
        cand_test_up = cwd.parent / "data" / "test.csv"
        if cand_train_up.exists() and cand_test_up.exists():
            return cand_train_up, cand_test_up
            
    return train_path, test_path


class ModelManager:
    """
    Manages loading, validation, training, evaluation, and inference of the Linear Regression model.
    """
    def __init__(self):
        self.model: Optional[LinearRegression] = None
        self.is_trained: bool = False
        self.training_error: Optional[str] = None
        self.metrics: Dict[str, float] = {}
        self.parameters: Dict[str, Any] = {}
        self.dataset_info: Dict[str, Any] = {}

    def train(self, train_path: Optional[Path] = None, test_path: Optional[Path] = None) -> bool:
        try:
            if train_path is None or test_path is None:
                train_path, test_path = resolve_data_paths()
                
            train_path = Path(train_path).resolve()
            test_path = Path(test_path).resolve()

            if not train_path.exists():
                raise FileNotFoundError(f"Training dataset not found at: {train_path}")
            if not test_path.exists():
                raise FileNotFoundError(f"Test dataset not found at: {test_path}")

            logger.info("Loading training data from %s", train_path)
            train_df = pd.read_csv(train_path)

            logger.info("Loading test data from %s", test_path)
            test_df = pd.read_csv(test_path)

            # Validate required columns
            for col in FEATURE_COLUMNS:
                if col not in train_df.columns:
                    raise ValueError(f"Missing required feature column in train.csv: {col}")
                if col not in test_df.columns:
                    raise ValueError(f"Missing required feature column in test.csv: {col}")

            if TRAIN_TARGET_COLUMN not in train_df.columns:
                raise ValueError(f"Missing target column in train.csv: {TRAIN_TARGET_COLUMN}")
            if TEST_TARGET_COLUMN not in test_df.columns:
                raise ValueError(f"Missing target column in test.csv: {TEST_TARGET_COLUMN}")

            # Check for non-finite values in training features and target
            X_train = train_df[FEATURE_COLUMNS].to_numpy(dtype=float)
            y_train = train_df[TRAIN_TARGET_COLUMN].to_numpy(dtype=float)

            if not np.all(np.isfinite(X_train)):
                raise ValueError("Training features contain NaN or infinite values.")
            if not np.all(np.isfinite(y_train)):
                raise ValueError("Training target contains NaN or infinite values.")

            if len(X_train) == 0:
                raise ValueError("Training dataset has 0 rows.")

            # Fit scikit-learn Multiple Linear Regression
            lr = LinearRegression(fit_intercept=True)
            lr.fit(X_train, y_train)

            # Evaluate on held-out test set
            X_test = test_df[FEATURE_COLUMNS].to_numpy(dtype=float)
            y_test = test_df[TEST_TARGET_COLUMN].to_numpy(dtype=float)

            if not np.all(np.isfinite(X_test)):
                raise ValueError("Test features contain NaN or infinite values.")
            if not np.all(np.isfinite(y_test)):
                raise ValueError("Test target contains NaN or infinite values.")

            # Raw predictions directly from model.predict
            y_test_pred = lr.predict(X_test)

            mae = float(mean_absolute_error(y_test, y_test_pred))
            mse = float(mean_squared_error(y_test, y_test_pred))
            rmse = float(np.sqrt(mse))
            r2 = float(r2_score(y_test, y_test_pred))

            self.model = lr
            self.is_trained = True
            self.training_error = None
            self.metrics = {
                "mae": round(mae, 4),
                "rmse": round(rmse, 4),
                "r2": round(r2, 4)
            }
            self.parameters = {
                "intercept": float(lr.intercept_),
                "coefficients": {
                    col: float(coef) for col, coef in zip(FEATURE_COLUMNS, lr.coef_)
                }
            }
            self.dataset_info = {
                "train_rows": len(train_df),
                "test_rows": len(test_df),
                "features": FEATURE_COLUMNS,
                "train_target": TRAIN_TARGET_COLUMN,
                "test_target": TEST_TARGET_COLUMN
            }

            logger.info("Model training succeeded. Test Metrics: MAE=%.4f, RMSE=%.4f, R2=%.4f", mae, rmse, r2)
            logger.info("Model parameters: Intercept=%.6f, Coefs=%s", lr.intercept_, self.parameters["coefficients"])
            return True

        except Exception as e:
            self.model = None
            self.is_trained = False
            self.training_error = str(e)
            logger.error("Model training failed: %s", e, exc_info=True)
            return False

    def predict(self, exam_1: float, exam_2: float, exam_3: float) -> Tuple[float, float]:
        """
        Takes validated marks, calls trained model.predict, and returns (raw_prediction, display_prediction).
        display_prediction is bounded to 0-100 and rounded to 1 decimal place.
        """
        if not self.is_trained or self.model is None:
            raise RuntimeError("Model is not trained or unavailable.")

        # Ensure exact feature order: exam_1, exam_2, exam_3
        features = np.array([[float(exam_1), float(exam_2), float(exam_3)]], dtype=float)
        raw_pred = float(self.model.predict(features)[0])
        display_pred = round(float(np.clip(raw_pred, 0.0, 100.0)), 1)
        return raw_pred, display_pred


# Global singleton instance
model_manager = ModelManager()
