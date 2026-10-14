import React from 'react';
import { Compass, GraduationCap, CheckCircle2, AlertCircle, RefreshCw } from 'lucide-react';

export default function Sidebar({ health, healthLoading, onRefreshHealth }) {
  const isReady = health && health.model_ready;

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-icon-wrapper">
          <GraduationCap className="brand-icon" size={26} />
        </div>
        <div className="brand-text">
          <span className="brand-title">ScorePilot</span>
          <span className="brand-subtitle">Academic ML Predictor</span>
        </div>
      </div>

      <nav className="sidebar-nav">
        <div className="nav-section-title">Navigation</div>
        <button className="nav-item active" type="button">
          <Compass size={18} className="nav-icon" />
          <span>Predict Score</span>
        </button>
      </nav>

      <div className="sidebar-status-card">
        <div className="status-header">
          <span className="status-label">Model Status</span>
          <button 
            type="button" 
            className="refresh-btn" 
            title="Refresh connection status"
            onClick={onRefreshHealth}
            disabled={healthLoading}
          >
            <RefreshCw size={13} className={healthLoading ? "spinning" : ""} />
          </button>
        </div>

        <div className="status-badge-row">
          {isReady ? (
            <span className="badge badge-success">
              <CheckCircle2 size={13} />
              <span>Model Online & Ready</span>
            </span>
          ) : (
            <span className="badge badge-error">
              <AlertCircle size={13} />
              <span>{healthLoading ? "Connecting..." : "Model Offline"}</span>
            </span>
          )}
        </div>

        {health && health.metrics && (
          <div className="status-meta">
            <div className="meta-row">
              <span className="meta-key">Algorithm:</span>
              <span className="meta-val">Linear Regression</span>
            </div>
            <div className="meta-row">
              <span className="meta-key">Test R²:</span>
              <span className="meta-val">{health.metrics.r2 ?? '—'}</span>
            </div>
            <div className="meta-row">
              <span className="meta-key">Test RMSE:</span>
              <span className="meta-val">{health.metrics.rmse ?? '—'} pts</span>
            </div>
          </div>
        )}
      </div>

      <div className="sidebar-footer">
        <p className="footer-note">AI/ML Lab Project &bull; 2026</p>
      </div>
    </aside>
  );
}
