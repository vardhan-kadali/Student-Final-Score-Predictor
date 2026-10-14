import React, { useState, useEffect, useCallback } from 'react';
import Sidebar from './components/Sidebar';
import PredictionForm from './components/PredictionForm';
import PredictionResult from './components/PredictionResult';
import ComparisonChart from './components/ComparisonChart';
import PredictionHistory from './components/PredictionHistory';
import { fetchHealth, predictScore } from './services/api';
import { AlertCircle, CheckCircle2, Cpu, Database, BookOpen, ShieldAlert } from 'lucide-react';
import './App.css';

export default function App() {
  const [health, setHealth] = useState(null);
  const [healthLoading, setHealthLoading] = useState(true);
  const [healthError, setHealthError] = useState(null);

  const [prediction, setPrediction] = useState(null);
  const [predictLoading, setPredictLoading] = useState(false);
  const [predictError, setPredictError] = useState(null);

  // In-memory prediction history (max 5, resets on page refresh)
  const [history, setHistory] = useState([]);

  // Load backend health & model metrics
  const loadHealth = useCallback(async () => {
    setHealthLoading(true);
    setHealthError(null);
    try {
      const data = await fetchHealth();
      setHealth(data);
    } catch (err) {
      setHealth(null);
      setHealthError(err.message || 'Unable to connect to ScorePilot backend server.');
    } finally {
      setHealthLoading(false);
    }
  }, []);

  useEffect(() => {
    loadHealth();
  }, [loadHealth]);

  const handlePredict = async ({ exam1, exam2, exam3 }) => {
    setPredictLoading(true);
    setPredictError(null);
    try {
      const res = await predictScore(exam1, exam2, exam3);
      setPrediction(res);

      // Prepend to in-memory session history (max 5)
      setHistory(prev => [
        {
          id: Date.now() + Math.random(),
          exam_1: res.exam_1,
          exam_2: res.exam_2,
          exam_3: res.exam_3,
          display_prediction: res.display_prediction,
          raw_prediction: res.raw_prediction,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })
        },
        ...prev
      ].slice(0, 5));
    } catch (err) {
      setPredictError(err.message || 'An unexpected error occurred during prediction.');
      // Failed predictions must never be recorded into history
    } finally {
      setPredictLoading(false);
    }
  };

  const handleClearHistory = () => {
    setHistory([]);
  };

  const isModelReady = health && health.model_ready;

  return (
    <div className="app-container">
      {/* Left Sidebar */}
      <Sidebar 
        health={health} 
        healthLoading={healthLoading} 
        onRefreshHealth={loadHealth} 
      />

      {/* Main Content Area */}
      <main className="main-content">
        {/* Top University Dashboard Header */}
        <header className="page-header">
          <div className="header-titles">
            <h1 className="page-title">Predict your final score</h1>
            <p className="page-subtitle">
              Enter your three exam marks to estimate your final score using a trained Linear Regression model.
            </p>
          </div>

          {/* Model Specification Info Tag */}
          <div className="model-spec-pill">
            <Cpu size={15} className="pill-icon" />
            <div className="pill-content">
              <span className="pill-title">Linear Regression (OLS)</span>
              <span className="pill-desc">3 Features &bull; Clean Target &bull; R² ≈ 0.71</span>
            </div>
          </div>
        </header>

        {/* System Error Banner if Backend is Unreachable */}
        {healthError && (
          <div className="alert-banner alert-banner-error animate-fade-in" role="alert">
            <ShieldAlert size={20} className="alert-icon" />
            <div className="alert-body">
              <span className="alert-title">Backend Service Unavailable</span>
              <p className="alert-message">
                Could not connect to FastAPI server at <code>http://127.0.0.1:8000</code>. Please ensure the backend server is running via Uvicorn. ({healthError})
              </p>
            </div>
            <button type="button" className="alert-retry-btn" onClick={loadHealth}>
              Retry Connection
            </button>
          </div>
        )}

        {/* Model Degraded Warning if Model failed to train */}
        {health && !health.model_ready && (
          <div className="alert-banner alert-banner-warning animate-fade-in" role="alert">
            <AlertCircle size={20} className="alert-icon" />
            <div className="alert-body">
              <span className="alert-title">Model Not Trained</span>
              <p className="alert-message">
                Backend is running, but the Linear Regression model could not be initialized: {health.training_error || 'Check server logs.'}
              </p>
            </div>
          </div>
        )}

        {/* Prediction Error Banner */}
        {predictError && (
          <div className="alert-banner alert-banner-error animate-fade-in" role="alert">
            <AlertCircle size={20} className="alert-icon" />
            <div className="alert-body">
              <span className="alert-title">Prediction Request Failed</span>
              <p className="alert-message">{predictError}</p>
            </div>
          </div>
        )}

        {/* Dashboard Grid */}
        <div className="dashboard-grid">
          {/* Form Column */}
          <section className="dashboard-col form-column">
            <PredictionForm 
              onPredict={handlePredict} 
              loading={predictLoading} 
              disabled={!isModelReady}
            />

            {/* In-Memory Session History */}
            <PredictionHistory 
              history={history} 
              onClearHistory={handleClearHistory} 
            />
          </section>

          {/* Result & Analysis Column */}
          <section className="dashboard-col results-column">
            {prediction ? (
              <>
                <PredictionResult result={prediction} />
                <ComparisonChart result={prediction} />
              </>
            ) : (
              <div className="card initial-empty-state">
                <div className="empty-icon-box">
                  <BookOpen size={36} className="empty-book-icon" />
                </div>
                <h3 className="empty-state-title">Awaiting Student Inputs</h3>
                <p className="empty-state-text">
                  Enter Exam 1, Exam 2, and Exam 3 marks on the left and click <strong>"Predict my score"</strong> to calculate your estimated final academic score and inspect the comparison chart.
                </p>

                {health && health.parameters && health.parameters.coefficients && (
                  <div className="model-equation-box">
                    <span className="equation-label">Trained Model Parameters:</span>
                    <code className="equation-code">
                      Final Score ≈ {health.parameters.intercept.toFixed(2)} + 
                      ({health.parameters.coefficients.exam_1.toFixed(3)} &times; E1) + 
                      ({health.parameters.coefficients.exam_2.toFixed(3)} &times; E2) + 
                      ({health.parameters.coefficients.exam_3.toFixed(3)} &times; E3)
                    </code>
                  </div>
                )}
              </div>
            )}
          </section>
        </div>
      </main>
    </div>
  );
}
