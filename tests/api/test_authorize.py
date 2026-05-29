import pytest
from tests.utils.assertions import APIAssertions
from tests.utils.qhub_reporter import QHubReporter


class TestAuthorizeAPI:
    def test_authorize_get(self, http_client, auth_headers, config):
        params = config["test_cases"]["authorize"]["params"]
        endpoint = config["test_cases"]["authorize"]["endpoint"]

        response = http_client.get(
            endpoint,
            params=params,
            headers=auth_headers
        )

        APIAssertions.assert_status_code(response, 200)
        print(f"Response: {response.text[:200]}")

    @pytest.mark.parametrize("client_id,expected", [
        ("weike-html5-dbg", 200),
        ("invalid-client", 401),
    ])
    def test_authorize_with_different_clients(self, http_client, auth_headers, client_id, expected):
        response = http_client.get(
            "/oauth2/authorize",
            params={
                "forcePopup": False,
                "client_id": client_id,
                "response_type": "w_code",
                "redirect_uri": "https://dbg.lizhiweike.com/console3/1114798831/operation?fr=classroom-eico-1"
            },
            headers=auth_headers
        )

        APIAssertions.assert_status_code(response, expected)

    def test_authorize_response_time(self, http_client, auth_headers, config):
        params = config["test_cases"]["authorize"]["params"]

        response = http_client.get(
            config["test_cases"]["authorize"]["endpoint"],
            params=params,
            headers=auth_headers
        )

        APIAssertions.assert_response_time(response, 3000)


def test_curl_to_test_case_example():
    """
    这个示例展示如何将 curl 命令快速转换为测试用例

    原始 curl:
    curl -X GET "https://dev.open.lizhiweike.com/oauth2/authorize?forcePopup=false&client_id=weike-html5-dbg&response_type=w_code&redirect_uri=https%3A%2F%2Fdbg.lizhiweike.com%2Fconsole3%2F1114798831%2Foperation%3Ffr%3Dclassroom-eico-1"
    """

    # 转换步骤:
    # 1. 提取 URL 和 params: GET + endpoint + query params
    # 2. 提取 headers: -H "key: value"
    # 3. 编写测试函数（见上面的 test_authorize_get）

    assert True
