from typing import Any, Dict, List
import requests
import logging

logger = logging.getLogger(__name__)


class APIAssertions:
    @staticmethod
    def assert_status_code(response: requests.Response, expected: int):
        actual = response.status_code
        if actual != expected:
            logger.error(f"Status code mismatch: expected {expected}, got {actual}")
            logger.error(f"Response body: {response.text}")
        assert actual == expected, f"Expected status {expected}, got {actual}"

    @staticmethod
    def assert_response_contains(response: requests.Response, *fields: str):
        data = response.json()
        for field in fields:
            assert field in data, f"Field '{field}' not found in response"

    @staticmethod
    def assert_field_equals(response: requests.Response, field: str, expected: Any):
        data = response.json()
        actual = data.get(field)
        assert actual == expected, f"Field '{field}': expected {expected}, got {actual}"

    @staticmethod
    def assert_field_not_empty(response: requests.Response, field: str):
        data = response.json()
        value = data.get(field)
        assert value not in [None, "", [], {}], f"Field '{field}' is empty"

    @staticmethod
    def assert_schema_valid(response: requests.Response, schema: Dict):
        data = response.json()
        for key, value_type in schema.items():
            assert key in data, f"Required field '{key}' missing"
            if value_type and not isinstance(data[key], value_type):
                raise TypeError(f"Field '{key}' should be {value_type.__name__}, got {type(data[key]).__name__}")

    @staticmethod
    def assert_response_time(response: requests.Response, max_ms: int):
        ms = response.elapsed.total_seconds() * 1000
        assert ms <= max_ms, f"Response time {ms:.2f}ms exceeds {max_ms}ms"

    @staticmethod
    def assert_success(response: requests.Response):
        APIAssertions.assert_status_code(response, 200)
        data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
        if "code" in data:
            assert data["code"] == 0 or data["code"] == "0", f"API returned error code: {data.get('code')}, message: {data.get('message')}"
