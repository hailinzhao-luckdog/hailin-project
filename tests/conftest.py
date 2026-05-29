import pytest
import yaml
import logging
from pathlib import Path
from tests.utils.http_client import HTTPClient

logger = logging.getLogger(__name__)


@pytest.fixture(scope="session")
def config():
    config_path = Path(__file__).parent / "config" / "config.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


@pytest.fixture(scope="session")
def base_url(config):
    env = config.get("env", "dev")
    return config["base_urls"].get(env)


@pytest.fixture(scope="function")
def http_client(base_url):
    client = HTTPClient(base_url=base_url)
    yield client
    client.close()


@pytest.fixture(scope="function")
def auth_headers():
    return {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_3_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.3.1 Mobile/15E148 Safari/604.1",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh-Hans;q=0.9",
        "Referer": "https://dbg.lizhiweike.com/console3/1114798831/operation?fr=classroom-eico-1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "same-site",
    }


@pytest.fixture(scope="session", autouse=True)
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, "rep_" + report.when, report)
