import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.ml import model_manager
from app.schemas import PredictRequest, PredictResponse, HealthResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("scorepilot.api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan context manager:
    Automatically trains the Linear Regression model when the backend starts.
    """
    logger.info("Initializing ScorePilot backend and executing automatic model training...")
    success = model_manager.train()
    if success:
        logger.info("Startup model training completed successfully. Model is ready for inference.")
    else:
        logger.error("Startup model training failed: %s", model_manager.training_error)
    yield
    logger.info("Shutting down ScorePilot backend...")


app = FastAPI(
    title="ScorePilot API — Student Final Score Predictor",
    description="FastAPI service for predicting student final academic scores using scikit-learn Multiple Linear Regression.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration: default local development origins combined with configurable FRONTEND_ORIGINS
DEFAULT_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]


def get_allowed_origins() -> list[str]:
    """
    Returns the list of allowed CORS origins, merging local defaults with any
    comma-separated domains provided in the FRONTEND_ORIGINS environment variable.
    """
    origins = list(DEFAULT_ORIGINS)
    env_origins = os.getenv("FRONTEND_ORIGINS", "")
    if env_origins:
        for item in env_origins.split(","):
            cleaned = item.strip().rstrip("/")
            if cleaned and cleaned not in origins:
                origins.append(cleaned)
    return origins


ALLOWED_ORIGINS = get_allowed_origins()

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Format Pydantic validation errors cleanly for frontend and API consumers.
    """
    errors = []
    for err in exc.errors():
        field = " -> ".join(str(loc) for loc in err.get("loc", []))
        msg = err.get("msg", "Validation error")
        errors.append(f"{field}: {msg}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Input validation failed", "errors": errors}
    )


@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Backend Health & Model Status",
    description="Returns backend running status, model readiness, parameters, and held-out test evaluation metrics."
)
async def health_check():
    is_ready = model_manager.is_trained and model_manager.model is not None
    return HealthResponse(
        status="ok" if is_ready else "degraded",
        model_loaded=is_ready,
        model_ready=is_ready,
        metrics=model_manager.metrics,
        parameters=model_manager.parameters,
        dataset_info=model_manager.dataset_info,
        training_error=model_manager.training_error
    )


@app.post(
    "/predict",
    response_model=PredictResponse,
    summary="Predict Student Final Score",
    description="Calculates predicted final score from exam_1, exam_2, and exam_3 using trained Multiple Linear Regression."
)
async def predict_score(payload: PredictRequest):
    if not model_manager.is_trained or model_manager.model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Prediction model is not ready. Training status: {model_manager.training_error or 'Not trained'}"
        )

    try:
        raw_pred, display_pred = model_manager.predict(
            payload.exam_1,
            payload.exam_2,
            payload.exam_3
        )
        return PredictResponse(
            exam_1=payload.exam_1,
            exam_2=payload.exam_2,
            exam_3=payload.exam_3,
            raw_prediction=round(raw_pred, 4),
            display_prediction=display_pred,
            status="success"
        )
    except Exception as e:
        logger.error("Inference error: %s", e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference error during score prediction: {str(e)}"
        )


@app.get("/", summary="Root status check")
async def root():
    return {
        "app": "ScorePilot — Student Final Score Predictor",
        "status": "online",
        "docs_url": "/docs",
        "health_url": "/health"
    }
