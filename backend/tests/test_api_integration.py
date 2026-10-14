import unittest
import urllib.request
import urllib.error
import json
import time
import subprocess
import sys
import os

PORT = 8009
BASE_URL = f"http://127.0.0.1:{PORT}"

class TestLiveAPIIntegration(unittest.TestCase):
    server_process = None

    @classmethod
    def setUpClass(cls):
        # Start uvicorn server in a subprocess
        env = os.environ.copy()
        env["PYTHONPATH"] = "backend"
        cls.server_process = subprocess.Popen(
            ["py", "-3.14", "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(PORT)],
            cwd="d:/Student-Final-Score-Predictor",
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait for server to come online
        max_attempts = 30
        for _ in range(max_attempts):
            try:
                with urllib.request.urlopen(f"{BASE_URL}/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except Exception:
                time.sleep(0.3)
        else:
            cls.tearDownClass()
            raise RuntimeError("Uvicorn server failed to start within timeout.")

    @classmethod
    def tearDownClass(cls):
        if cls.server_process:
            cls.server_process.terminate()
            try:
                cls.server_process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                cls.server_process.kill()

    def test_live_health_endpoint(self):
        req = urllib.request.Request(f"{BASE_URL}/health")
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode())
            self.assertEqual(data["status"], "ok")
            self.assertTrue(data["model_ready"])
            self.assertEqual(data["metrics"]["mae"], 5.4939)
            self.assertEqual(data["metrics"]["rmse"], 7.0856)
            self.assertEqual(data["metrics"]["r2"], 0.7145)

    def test_live_predict_valid(self):
        payload = json.dumps({"exam_1": 85.0, "exam_2": 90.0, "exam_3": 95.0}).encode("utf-8")
        req = urllib.request.Request(
            f"{BASE_URL}/predict",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode())
            self.assertEqual(data["status"], "success")
            self.assertEqual(data["exam_1"], 85.0)
            self.assertEqual(data["exam_2"], 90.0)
            self.assertEqual(data["exam_3"], 95.0)
            self.assertIn("raw_prediction", data)
            self.assertIn("display_prediction", data)
            self.assertIsInstance(data["display_prediction"], float)

    def test_live_predict_out_of_range(self):
        payload = json.dumps({"exam_1": 150.0, "exam_2": 90.0, "exam_3": 95.0}).encode("utf-8")
        req = urllib.request.Request(
            f"{BASE_URL}/predict",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 422)

    def test_live_predict_missing_field(self):
        payload = json.dumps({"exam_1": 85.0, "exam_2": 90.0}).encode("utf-8")
        req = urllib.request.Request(
            f"{BASE_URL}/predict",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 422)

    def test_live_docs_available(self):
        req = urllib.request.Request(f"{BASE_URL}/docs")
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(resp.status, 200)


if __name__ == "__main__":
    unittest.main()
