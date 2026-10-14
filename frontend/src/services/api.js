const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

/**
 * Fetch backend health status and trained model metrics.
 */
export async function fetchHealth() {
  const response = await fetch(`${API_BASE_URL}/health`, {
    headers: {
      'Accept': 'application/json',
    },
  });
  if (!response.ok) {
    throw new Error(`Health check failed with status: ${response.status}`);
  }
  return await response.json();
}

/**
 * Send 3 exam marks to the backend for Multiple Linear Regression prediction.
 * @param {number} exam1 
 * @param {number} exam2 
 * @param {number} exam3 
 */
export async function predictScore(exam1, exam2, exam3) {
  const response = await fetch(`${API_BASE_URL}/predict`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json',
    },
    body: JSON.stringify({
      exam_1: parseFloat(exam1),
      exam_2: parseFloat(exam2),
      exam_3: parseFloat(exam3),
    }),
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    if (data && data.errors && Array.isArray(data.errors)) {
      throw new Error(data.errors.join(' | '));
    }
    if (data && data.detail) {
      throw new Error(typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail));
    }
    throw new Error(`Server returned HTTP ${response.status}: ${response.statusText}`);
  }

  return data;
}
