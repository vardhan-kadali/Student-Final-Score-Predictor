import React, { useState } from 'react';
import { Send, Sparkles, AlertTriangle } from 'lucide-react';

export default function PredictionForm({ onPredict, loading, disabled }) {
  const [exam1, setExam1] = useState('');
  const [exam2, setExam2] = useState('');
  const [exam3, setExam3] = useState('');
  const [errors, setErrors] = useState({});

  const validate = () => {
    const newErrors = {};
    const validateField = (val, name) => {
      if (val === '' || val === null || val === undefined) {
        return `${name} is required.`;
      }
      const num = Number(val);
      if (isNaN(num)) {
        return `${name} must be a valid number.`;
      }
      if (num < 0 || num > 100) {
        return `${name} must be between 0 and 100.`;
      }
      return null;
    };

    const err1 = validateField(exam1, 'Exam 1');
    const err2 = validateField(exam2, 'Exam 2');
    const err3 = validateField(exam3, 'Exam 3');

    if (err1) newErrors.exam1 = err1;
    if (err2) newErrors.exam2 = err2;
    if (err3) newErrors.exam3 = err3;

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!validate()) return;
    onPredict({
      exam1: parseFloat(exam1),
      exam2: parseFloat(exam2),
      exam3: parseFloat(exam3)
    });
  };

  const applyPreset = (e1, e2, e3) => {
    setExam1(e1.toString());
    setExam2(e2.toString());
    setExam3(e3.toString());
    setErrors({});
  };

  return (
    <div className="card form-card">
      <div className="card-header">
        <h2 className="card-title">Enter Exam Marks</h2>
        <p className="card-subtitle">Input marks scored out of 100 in each semester exam.</p>
      </div>

      <form onSubmit={handleSubmit} noValidate>
        <div className="inputs-grid">
          {/* Exam 1 */}
          <div className={`form-group ${errors.exam1 ? 'has-error' : ''}`}>
            <label htmlFor="exam_1_input" className="form-label">
              Exam 1 Mark
              <span className="scale-indicator">(0–100)</span>
            </label>
            <div className="input-wrapper">
              <input
                id="exam_1_input"
                type="number"
                min="0"
                max="100"
                step="any"
                placeholder="e.g. 78"
                value={exam1}
                onChange={(e) => {
                  setExam1(e.target.value);
                  if (errors.exam1) setErrors(prev => ({ ...prev, exam1: null }));
                }}
                className="form-input"
                disabled={loading}
              />
              <span className="input-suffix">/100</span>
            </div>
            {errors.exam1 && <span className="error-text">{errors.exam1}</span>}
          </div>

          {/* Exam 2 */}
          <div className={`form-group ${errors.exam2 ? 'has-error' : ''}`}>
            <label htmlFor="exam_2_input" className="form-label">
              Exam 2 Mark
              <span className="scale-indicator">(0–100)</span>
            </label>
            <div className="input-wrapper">
              <input
                id="exam_2_input"
                type="number"
                min="0"
                max="100"
                step="any"
                placeholder="e.g. 84"
                value={exam2}
                onChange={(e) => {
                  setExam2(e.target.value);
                  if (errors.exam2) setErrors(prev => ({ ...prev, exam2: null }));
                }}
                className="form-input"
                disabled={loading}
              />
              <span className="input-suffix">/100</span>
            </div>
            {errors.exam2 && <span className="error-text">{errors.exam2}</span>}
          </div>

          {/* Exam 3 */}
          <div className={`form-group ${errors.exam3 ? 'has-error' : ''}`}>
            <label htmlFor="exam_3_input" className="form-label">
              Exam 3 Mark
              <span className="scale-indicator">(0–100)</span>
            </label>
            <div className="input-wrapper">
              <input
                id="exam_3_input"
                type="number"
                min="0"
                max="100"
                step="any"
                placeholder="e.g. 88"
                value={exam3}
                onChange={(e) => {
                  setExam3(e.target.value);
                  if (errors.exam3) setErrors(prev => ({ ...prev, exam3: null }));
                }}
                className="form-input"
                disabled={loading}
              />
              <span className="input-suffix">/100</span>
            </div>
            {errors.exam3 && <span className="error-text">{errors.exam3}</span>}
          </div>
        </div>

        {/* Quick Sample Presets for Lab Viva / Demo */}
        <div className="presets-row">
          <span className="presets-label">
            <Sparkles size={14} /> Quick Samples:
          </span>
          <button
            type="button"
            className="preset-btn"
            onClick={() => applyPreset(88, 92, 94)}
            disabled={loading}
          >
            High Achiever (88, 92, 94)
          </button>
          <button
            type="button"
            className="preset-btn"
            onClick={() => applyPreset(76, 80, 84)}
            disabled={loading}
          >
            Average (76, 80, 84)
          </button>
          <button
            type="button"
            className="preset-btn"
            onClick={() => applyPreset(54, 60, 58)}
            disabled={loading}
          >
            Needs Support (54, 60, 58)
          </button>
        </div>

        {/* Primary Action Button */}
        <div className="form-actions">
          <button
            id="predict_button"
            type="submit"
            className="btn btn-primary"
            disabled={loading || disabled}
          >
            {loading ? (
              <>
                <span className="btn-spinner" />
                <span>Calculating Linear Regression...</span>
              </>
            ) : (
              <>
                <Send size={16} />
                <span>Predict my score</span>
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
