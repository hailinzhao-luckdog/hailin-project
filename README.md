# 接口自动化测试框架

基于 Python + Requests + Pytest 的接口自动化测试框架

## 目录结构

```
hailin-project/
├── tests/
│   ├── api/              # 测试用例
│   ├── config/           # 配置文件
│   ├── utils/            # 工具类
│   ├── reports/          # 测试报告
│   └── conftest.py       # pytest 配置
├── requirements.txt
├── pytest.ini
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境

编辑 `tests/config/config.yaml`，设置测试环境和 QHub 配置

### 3. 运行测试

```bash
# 运行所有测试
pytest

# 运行特定文件
pytest tests/api/test_authorize.py

# 运行特定测试
pytest tests/api/test_authorize.py::TestAuthorizeAPI::test_authorize_get

# 生成 HTML 报告
pytest --html=tests/reports/report.html
```

## Curl 命令转测试用例

### 方式 1：使用转换工具

```bash
python tests/utils/curl_converter.py \
  'curl -X GET "https://example.com/api" -H "Authorization: Bearer token"' \
  --name test_my_api \
  --base-url https://example.com \
  --output tests/api/test_my_api.py
```

### 方式 2：手动转换

1. 从 curl 命令提取：
   - Method: `-X GET`
   - URL: 引号中的 URL
   - Headers: `-H "key: value"`
   - Body: `-d '{"key": "value"}'`

2. 编写测试函数：

```python
def test_my_api(http_client):
    response = http_client.get(
        "/api/endpoint",
        params={"key": "value"},
        headers={"Authorization": "Bearer token"}
    )
    APIAssertions.assert_status_code(response, 200)
```

## QHub 提交

配置 QHub 后，测试结果会自动提交：

```yaml
qhub:
  enabled: true
  api_url: https://qhub.example.com/api/v1
  project_id: your-project-id
  token: your-token
```

## 常用断言

```python
APIAssertions.assert_status_code(response, 200)
APIAssertions.assert_field_equals(response, "code", 0)
APIAssertions.assert_field_not_empty(response, "data")
APIAssertions.assert_response_time(response, 3000)
APIAssertions.assert_success(response)
```

## 测试报告

- HTML 报告：`tests/reports/report.html`
- JSON 报告：`tests/reports/report.json`
- QHub：自动提交（需配置）
