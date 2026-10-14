import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';
import { BarChart3 } from 'lucide-react';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

export default function ComparisonChart({ result }) {
  if (!result) return null;

  const data = {
    labels: ['Exam 1', 'Exam 2', 'Exam 3', 'Predicted Final'],
    datasets: [
      {
        label: 'Score (out of 100)',
        data: [result.exam_1, result.exam_2, result.exam_3, result.display_prediction],
        backgroundColor: [
          'rgba(59, 130, 246, 0.75)',  // Exam 1: Soft university blue
          'rgba(37, 99, 235, 0.75)',   // Exam 2: Mid blue
          'rgba(29, 78, 216, 0.75)',   // Exam 3: Darker blue
          'rgba(16, 185, 129, 0.90)',  // Predicted Final: Emerald green highlight
        ],
        borderColor: [
          '#3B82F6',
          '#2563EB',
          '#1D4ED8',
          '#10B981',
        ],
        borderWidth: 2,
        borderRadius: 8,
        borderSkipped: false,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false,
      },
      tooltip: {
        backgroundColor: '#10264A',
        titleFont: { size: 14, weight: 'bold' },
        bodyFont: { size: 13 },
        padding: 12,
        cornerRadius: 8,
        callbacks: {
          label: function(context) {
            return ` Mark: ${context.parsed.y.toFixed(1)} / 100`;
          }
        }
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        max: 100,
        ticks: {
          stepSize: 20,
          font: { family: 'inherit', size: 12 },
          color: '#64748B',
        },
        grid: {
          color: '#F1F5F9',
        },
        title: {
          display: true,
          text: 'Marks / Grade Scale',
          color: '#64748B',
          font: { size: 12, weight: '600' }
        }
      },
      x: {
        ticks: {
          font: { family: 'inherit', size: 13, weight: '600' },
          color: '#10264A',
        },
        grid: {
          display: false,
        },
      },
    },
  };

  return (
    <div className="card chart-card animate-fade-in">
      <div className="card-header">
        <div className="chart-header-title">
          <BarChart3 size={20} className="chart-title-icon" />
          <h3 className="card-title">Score Comparison Analysis</h3>
        </div>
        <p className="card-subtitle">
          Side-by-side comparison of individual exam inputs versus the model's final score estimate.
        </p>
      </div>
      <div className="chart-container" style={{ position: 'relative', height: '280px', width: '100%' }}>
        <Bar data={data} options={options} />
      </div>
    </div>
  );
}
