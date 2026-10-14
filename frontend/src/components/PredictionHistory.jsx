import React from 'react';
import { History, Trash2, ArrowRight } from 'lucide-react';

export default function PredictionHistory({ history, onClearHistory }) {
  if (!history || history.length === 0) {
    return (
      <div className="card history-card">
        <div className="card-header">
          <div className="history-header-row">
            <div className="history-title-wrap">
              <History size={18} className="history-icon" />
              <h3 className="card-title">Session Prediction History</h3>
            </div>
          </div>
          <p className="card-subtitle">In-memory log of recent predictions made during this active session.</p>
        </div>
        <div className="empty-history">
          <p className="empty-text">No predictions made yet in this session.</p>
          <span className="empty-subtext">Submit your exam marks above to see recent estimates recorded here.</span>
        </div>
      </div>
    );
  }

  return (
    <div className="card history-card animate-fade-in">
      <div className="card-header">
        <div className="history-header-row">
          <div className="history-title-wrap">
            <History size={18} className="history-icon" />
            <h3 className="card-title">Session Prediction History</h3>
            <span className="history-count-badge">{history.length} / 5</span>
          </div>
          <button
            type="button"
            className="clear-history-btn"
            onClick={onClearHistory}
            title="Clear current session predictions"
          >
            <Trash2 size={14} />
            <span>Clear history</span>
          </button>
        </div>
        <p className="card-subtitle">
          Showing up to the latest 5 successful calculations. Resets upon page reload.
        </p>
      </div>

      <div className="history-table-wrapper">
        <table className="history-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Exam 1</th>
              <th>Exam 2</th>
              <th>Exam 3</th>
              <th>Predicted Final</th>
            </tr>
          </thead>
          <tbody>
            {history.map((item, idx) => (
              <tr key={item.id || idx} className="history-row">
                <td className="row-index">#{idx + 1}</td>
                <td>{item.exam_1}</td>
                <td>{item.exam_2}</td>
                <td>{item.exam_3}</td>
                <td className="score-cell">
                  <span className="history-score-badge">
                    {item.display_prediction.toFixed(1)}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
