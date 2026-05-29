#!/usr/bin/env python3
"""
Curl to Test Case Converter
快速将 curl 命令转换为 pytest 测试用例
"""

import re
import argparse
from pathlib import Path


class CurlConverter:
    def __init__(self, curl_command: str):
        self.curl = curl_command.strip()
        self.method = "GET"
        self.url = ""
        self.headers = {}
        self.params = {}
        self.body = None

    def parse(self) -> dict:
        for line in self.curl.split(" \\\n"):
            line = line.strip()

            if line.startswith("curl"):
                parts = line.split()
                if "-X" in parts:
                    idx = parts.index("-X")
                    self.method = parts[idx + 1].upper() if idx + 1 < len(parts) else "GET"
                if "http" in line:
                    url_match = re.search(r'"(https?://[^"]+)"', line)
                    if url_match:
                        self.url = url_match.group(1)

            elif line.startswith("-H") or line.startswith("--header"):
                header_match = re.search(r'"([^:]+):\s*([^"]+)"', line)
                if header_match:
                    key, value = header_match.groups()
                    self.headers[key] = value

            elif line.startswith("-d") or line.startswith("--data") or line.startswith("--data-raw"):
                data_match = re.search(r'"(.+)"', line)
                if data_match:
                    import json
                    try:
                        self.body = json.loads(data_match.group(1))
                    except:
                        self.body = data_match.group(1)

        return {
            "method": self.method,
            "url": self.url,
            "headers": self.headers,
            "params": self.params,
            "body": self.body
        }

    def extract_endpoint(self, base_url: str) -> str:
        if self.url.startswith(base_url):
            return self.url[len(base_url):]
        return self.url

    def generate_test_code(self, test_name: str = "test_api_request", base_url: str = "") -> str:
        parsed = self.parse()
        endpoint = self.extract_endpoint(base_url) if base_url else parsed["url"]

        code = f'''
    def {test_name}(self, http_client):
        """Auto-generated from curl command"""
        response = http_client.{parsed["method"].lower()}(
            "{endpoint}",
'''

        if parsed["params"]:
            code += f'            params={parsed["params"]},\n'

        headers_str = ",\n".join([f'                "{k}": "{v}"' for k, v in parsed["headers"].items()])
        if headers_str:
            code += f'            headers={{{headers_str}}},\n'

        if parsed["body"]:
            if isinstance(parsed["body"], dict):
                import json
                code += f'            json={json.dumps(parsed["body"])},\n'
            else:
                code += f'            data="{parsed["body"]}",\n'

        code += '        )\n\n'
        code += '        APIAssertions.assert_status_code(response, 200)\n'
        code += '        print(f"Response: {response.json()}")\n'

        return code


def main():
    parser = argparse.ArgumentParser(description="Convert curl to pytest test case")
    parser.add_argument("curl", help='Curl command (use quotes)')
    parser.add_argument("--name", default="test_api_request", help="Test function name")
    parser.add_argument("--base-url", default="", help="Base URL to strip from endpoint")
    parser.add_argument("--output", help="Output file path")

    args = parser.parse_args()

    converter = CurlConverter(args.curl)
    code = converter.generate_test_code(args.name, args.base_url)

    if args.output:
        with open(args.output, 'w') as f:
            f.write(code)
        print(f"Test case written to {args.output}")
    else:
        print(code)


if __name__ == "__main__":
    main()
