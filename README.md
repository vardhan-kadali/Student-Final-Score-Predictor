# ScorePilot — Student Final Score Predictor

**ScorePilot** is an end-to-end, production-ready machine learning web application built for the AI/ML lab assignment: *“Code an application of Linear Regression.”*

The application uses genuine **Multiple Linear Regression** (`sklearn.linear_model.LinearRegression`) to predict a student's final academic score based on three semester exam marks (`exam_1`, `exam_2`, and `exam_3`).

---

## 1. System Architecture

```
                          ┌────────────────────────┐
                          │   React + Vite UI      │
                          │ (Port 5173 / Dashbaord)│
                          └───────────┬────────────┘
                                      │ HTTP (JSON)
                                      ▼
                          ┌────────────────────────┐
                          │     FastAPI Backend    │
                          │   (Port 8000 / Python) │
                          └───────────┬────────────┘
                                      │ Lifespan Startup
                                      ▼
                      ┌────────────────────────────────┐
                      │    sklearn.linear_model        │
                      │       LinearRegression         │
                      │  Learned on data/train.csv     │
                      └───────────────┬────────────────┘
                                      │ Evaluated on
                                      ▼
                      ┌────────────────────────────────┐
                      │         data/test.csv          │
                      │   MAE: 5.49 | R²: 0.7145       │
                      └────────────────────────────────┘
```

- **Frontend:** React 18, Vite, Chart.js, react-chartjs-2, Lucide icons, custom responsive CSS design system (Blue & White University Dashboard).
- **Backend:** Python 3.14, FastAPI, Uvicorn, Pydantic v2.
- **Machine Learning Engine:** scikit-learn (`LinearRegression`), pandas, NumPy.
- **Zero Hardcoding:** The backend loads `data/train.csv` and fits the model dynamically on startup. All predictions and evaluation metrics come from `model.predict()`.

---

## 2. Dataset & ML Decisions

### Input Features
The model takes **exactly three input features**:
- `exam_1`: Discrete exam mark between 0 and 100.
- `exam_2`: Discrete exam mark between 0 and 100.
- `exam_3`: Discrete exam mark between 0 and 100.

### Target Selection Rationale
- **Training File (`data/train.csv` — 750 rows):** Contains both `final_score` and `true_final_score`.
  - Audit revealed that `train.csv['final_score']` has artificial label noise in 15.1% of records (up to 66-point drops/spikes) originated from Cleanlab's regression label noise benchmark.
  - `train.csv['true_final_score']` represents the clean, uncorrupted academic performance.
  - **Decision:** The model trains strictly on **`true_final_score`**, ensuring the regression hyperplane learns true academic relationships rather than fitting synthetic errors.
- **Evaluation File (`data/test.csv` — 229 rows):** Evaluated against held-out `test.csv['final_score']`.
- **Target Definition Limitation:** `train.csv['true_final_score']` is uncapped (contains values up to 107.1 due to teacher bonus points), whereas `test.csv['final_score']` is capped at 100.0. Linear regression is unconstrained; therefore, the model is linear throughout, while extreme high scores are capped at the boundary.

### Raw Prediction vs Display Policy
- `raw_prediction`: Direct float output from `model.predict([[exam_1, exam_2, exam_3]])`.
- `display_prediction`: Bounded to $[0.0, 100.0]$ and rounded to 1 decimal place:
  $$\text{display\_prediction} = \text{round}(\min(100.0, \max(0.0, \text{raw\_prediction})), 1)$$
- All model evaluation metrics (MAE, RMSE, $R^2$) are computed on raw predictions to preserve mathematical rigor.

---

## 3. Measured Model Parameters & Performance

The model learns these exact parameters dynamically at startup:

$$\hat{y} = -3.820576 + 0.307434 \cdot \text{exam\_1} + 0.306424 \cdot \text{exam\_2} + 0.438475 \cdot \text{exam\_3}$$

| Parameter / Metric | Measured Value | Description |
| :--- | :--- | :--- |
| **Intercept ($\beta_0$)** | `-3.820576` | Base baseline mark |
| **Exam 1 Weight ($\beta_1$)** | `+0.307434` | ~30.7% weighting |
| **Exam 2 Weight ($\beta_2$)** | `+0.306424` | ~30.6% weighting |
| **Exam 3 Weight ($\beta_3$)** | `+0.438475` | ~43.8% weighting |
| **Test MAE** | `5.4939` | Average absolute test error in points |
| **Test RMSE** | `7.0856` | Root mean squared test error |
| **Test $R^2$** | `0.7145` | Explains 71.45% of final grade variance |

*Note on error floor:* Because teacher behavioral notes (`+10` or `-10` bonus/penalties) are omitted from the model inputs (as the web app only collects exam marks), an irreducible error floor of ~5.5 points exists.

---

## 4. Getting Started & Running Locally

### Prerequisites
- Python 3.11+ (Python 3.14 verified) with `fastapi`, `uvicorn`, `scikit-learn`, `pandas`, `numpy`.
- Node.js v18+ (Node v24.14 verified) and `npm`.

### Step 1: Start the FastAPI Backend
Open a Windows PowerShell terminal in the project root:

```powershell
# Set python path and start backend server
$env:PYTHONPATH="backend"
py -3.14 -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The backend will automatically load the CSVs, train the model, log evaluation metrics, and serve the API at:
- **API Base:** `http://127.0.0.1:8000`
- **Interactive OpenAPI Documentation:** `http://127.0.0.1:8000/docs`
- **Health Check Endpoint:** `http://127.0.0.1:8000/health`

### Step 2: Start the React + Vite Frontend
Open a second Windows PowerShell terminal:

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

Open your browser at:
- **Web Application:** `http://127.0.0.1:5173`

---

## 5. API Endpoints

### 1. `GET /health`
Returns backend health, model readiness, parameters, and held-out test evaluation metrics.

**Sample Response:**
```json
{
  "status": "ok",
  "model_loaded": true,
  "model_ready": true,
  "metrics": {
    "mae": 5.4939,
    "rmse": 7.0856,
    "r2": 0.7145
  },
  "parameters": {
    "intercept": -3.820576,
    "coefficients": {
      "exam_1": 0.307434,
      "exam_2": 0.306424,
      "exam_3": 0.438475
    }
  },
  "dataset_info": {
    "train_rows": 750,
    "test_rows": 229,
    "features": ["exam_1", "exam_2", "exam_3"],
    "train_target": "true_final_score",
    "test_target": "final_score"
  },
  "training_error": null
}
```

### 2. `POST /predict`
Accepts three exam marks and computes the predicted final score.

**Sample Request:**
```json
{
  "exam_1": 85.0,
  "exam_2": 90.0,
  "exam_3": 92.0
}
```

**Sample Response:**
```json
{
  "exam_1": 85.0,
  "exam_2": 90.0,
  "exam_3": 92.0,
  "raw_prediction": 90.2292,
  "display_prediction": 90.2,
  "status": "success"
}
```

**Input Validation:**
- Values outside $[0.0, 100.0]$ return HTTP 422 with a descriptive validation error.
- Non-finite numbers (`NaN`, `Infinity`) and missing fields return HTTP 422.

---

## 6. Running Tests & Verifications

### Automated Backend Tests
Run the comprehensive 12-test suite covering model training, health check, prediction accuracy, input validation, non-finite values, and clipping:

```powershell
$env:PYTHONPATH="backend"
py -3.14 -m unittest discover -s backend/tests -p "test_*.py"
```

### Production Frontend Build
Verify that the React production bundle compiles cleanly:

```powershell
cd frontend
npm run build
```

---

## 7. Project Structure

```
d:/Student-Final-Score-Predictor/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI app, lifespan training, endpoints, CORS
│   │   ├── ml.py            # ModelManager: CSV loading, LinearRegression fit, metrics
│   │   └── schemas.py       # Pydantic request/response validation schemas
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_backend.py  # 12 automated unit/integration tests
│   │   └── test_api_integration.py # Live HTTP Uvicorn network test
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ComparisonChart.jsx   # Chart.js bar chart (exams vs prediction)
│   │   │   ├── PredictionForm.jsx    # 3 inputs, validation, quick presets
│   │   │   ├── PredictionHistory.jsx # Latest 5 session predictions, clear action
│   │   │   ├── PredictionResult.jsx  # Score display, progress bar, disclaimer
│   │   │   └── Sidebar.jsx           # University branding, model status badge
│   │   ├── services/
│   │   │   └── api.js        # Fetch API wrapper
│   │   ├── App.jsx           # Master dashboard state and layout
│   │   ├── App.css           # Blue & White University Dashboard styling
│   │   ├── index.css         # Design tokens & typography
│   │   └── main.jsx
│   ├── public/
│   │   └── favicon.svg       # Graduation cap icon
│   ├── index.html            # Application entry
│   ├── package.json
│   └── vite.config.js
├── data/
│   ├── train.csv             # 750 student training records
│   └── test.csv              # 229 student test records
├── .gitignore
└── README.md
```

---

## 8. License & Attribution
- Dataset source: [Cleanlab Student Grades Regression Benchmark](https://huggingface.co/datasets/Cleanlab/student-grades-regression).
- Project developed for AI/ML Lab coursework on Multiple Linear Regression.
