import requests
import json
import logging
from typing import Dict, List, Any
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class QHubReporter:
    def __init__(self, config: Dict):
        self.config = config.get("qhub", {})
        self.api_url = self.config.get("api_url", "")
        self.project_id = self.config.get("project_id", "")
        self.token = self.config.get("token", "")
        self.enabled = self.config.get("enabled", False)

        if self.enabled:
            self.session = requests.Session()
            self.session.headers.update({
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json"
            })

    def submit_test_results(self, test_results: Dict):
        if not self.enabled:
            logger.warning("QHub submission is disabled in config")
            return

        try:
            payload = {
                "project_id": self.project_id,
                "test_run": {
                    "timestamp": datetime.utcnow().isoformat(),
                    "summary": self._create_summary(test_results),
                    "results": test_results
                }
            }

            response = self.session.post(
                f"{self.api_url}/test-runs",
                json=payload
            )

            if response.status_code == 200:
                logger.info(f"Results submitted to QHub: {response.json().get('run_id')}")
            else:
                logger.error(f"Failed to submit to QHub: {response.status_code} - {response.text}")

        except Exception as e:
            logger.error(f"Error submitting to QHub: {e}")

    def _create_summary(self, results: Dict) -> Dict:
        return {
            "total": results.get("total", 0),
            "passed": results.get("passed", 0),
            "failed": results.get("failed", 0),
            "skipped": results.get("skipped", 0),
            "duration": results.get("duration", 0),
        }

    def submit_from_json_report(self, json_path: str):
        json_path = Path(json_path)
        if not json_path.exists():
            logger.error(f"JSON report not found: {json_path}")
            return

        with open(json_path) as f:
            data = json.load(f)

        test_results = {
            "total": data.get("summary", {}).get("total", 0),
            "passed": data.get("summary", {}).get("passed", 0),
            "failed": data.get("summary", {}).get("failed", 0),
            "skipped": data.get("summary", {}).get("skipped", 0),
            "duration": data.get("summary", {}).get("duration", 0),
            "tests": self._extract_test_cases(data)
        }

        self.submit_test_results(test_results)

    def _extract_test_cases(self, data: Dict) -> List[Dict]:
        tests = []
        for test_id, test in data.get("tests", {}).items():
            tests.append({
                "name": test.get("name", ""),
                "nodeid": test.get("nodeid", ""),
                "outcome": test.get("outcome", ""),
                "duration": test.get("duration", 0),
                "setup": test.get("setup", {}),
                "call": test.get("call", {}),
                "teardown": test.get("teardown", {})
            })
        return tests
