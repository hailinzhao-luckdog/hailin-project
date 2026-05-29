import requests
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class HTTPClient:
    def __init__(self, base_url: str = "", timeout: int = 30):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.default_headers = {
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_3_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.3.1 Mobile/15E148 Safari/604.1",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh-Hans;q=0.9",
        }

    def request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}/{endpoint.lstrip('/')}" if self.base_url else endpoint

        headers = {**self.default_headers, **kwargs.pop("headers", {})}
        kwargs["headers"] = headers
        kwargs["timeout"] = kwargs.get("timeout", self.timeout)

        logger.info(f"Request: {method} {url}")
        logger.debug(f"Headers: {headers}")
        logger.debug(f"Params: {kwargs.get('params')}")
        logger.debug(f"Body: {kwargs.get('json') or kwargs.get('data')}")

        response = self.session.request(method, url, **kwargs)

        logger.info(f"Response: Status {response.status_code}")
        logger.debug(f"Response Body: {response.text[:500]}")

        return response

    def get(self, endpoint: str, params: Optional[Dict] = None, **kwargs):
        return self.request("GET", endpoint, params=params, **kwargs)

    def post(self, endpoint: str, json: Optional[Dict] = None, data: Any = None, **kwargs):
        return self.request("POST", endpoint, json=json, data=data, **kwargs)

    def put(self, endpoint: str, json: Optional[Dict] = None, **kwargs):
        return self.request("PUT", endpoint, json=json, **kwargs)

    def delete(self, endpoint: str, **kwargs):
        return self.request("DELETE", endpoint, **kwargs)

    def set_auth_token(self, token: str, token_type: str = "Bearer"):
        self.default_headers["Authorization"] = f"{token_type} {token}"

    def close(self):
        self.session.close()
