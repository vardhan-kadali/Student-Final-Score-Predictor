import React from 'react';
import { Award, Info, CheckCircle, TrendingUp } from 'lucide-react';

export default function PredictionResult({ result }) {
  if (!result) return null;

  const score = result.display_prediction;
  const rawScore = result.raw_prediction;

  // Academic tier classification based on standard university grading
  let tier = { label: 'First Class Honours', color: 'tier-distinction' };
  if (score < 40) {
    tier = { label: 'Fail / Academic Review', color: 'tier-fail' };
  } else if (score < 50) {
    tier = { label: 'Third Class / Pass', color: 'tier-third' };
  } else if (score < 60) {
    tier = { label: 'Second Class (Lower)', color: 'tier-2-2' };
  } else if (score < 70) {
    tier = { label: 'Second Class (Upper)', color: 'tier-2-1' };
  }

  return (
    <div className="card result-card animate-fade-in">
      <div className="result-header">
        <div className="result-badge-tier">
          <Award size={16} />
          <span>{tier.label}</span>
        </div>
        <span className="result-status-tag">
          <CheckCircle size={14} /> Verified API Prediction
        </span>
      </div>

      <div className="result-body">
        <div className="score-presentation">
          <span className="result-label">Predicted final score</span>
          <div className="score-display-wrapper">
            <span className="score-number">{score.toFixed(1)}</span>
            <span className="score-max">/ 100</span>
          </div>
          <div className="score-progress-track">
            <div 
              className="score-progress-fill" 
              style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
            />
          </div>
        </div>

        <div className="result-details-grid">
          <div className="detail-item">
            <span className="detail-label">Exam 1 Input</span>
            <span className="detail-value">{result.exam_1}/100</span>
          </div>
          <div className="detail-item">
            <span className="detail-label">Exam 2 Input</span>
            <span className="detail-value">{result.exam_2}/100</span>
          </div>
          <div className="detail-item">
            <span className="detail-label">Exam 3 Input</span>
            <span className="detail-value">{result.exam_3}/100</span>
          </div>
          <div className="detail-item">
            <span className="detail-label">Raw Model Output</span>
            <span className="detail-value font-mono">{rawScore.toFixed(3)}</span>
          </div>
        </div>
      </div>

      <div className="result-disclaimer">
        <Info size={16} className="disclaimer-icon" />
        <p className="disclaimer-text">
          <strong>Academic Disclaimer:</strong> This score is an estimate produced by a Multiple Linear Regression model trained on student historical performance data. It is intended for academic guidance and advising, not a guarantee of the student's actual final grade.
        </p>
      </div>
    </div>
  );
}
