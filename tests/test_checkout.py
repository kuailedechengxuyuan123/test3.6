import requests
import pytest
from app.checkout_service import app
import threading
import time


# Fixture：统一管理 Flask 服务生命周期（所有用例共享，自动启停）
@pytest.fixture(scope="session", autouse=True)
def flask_server():
    # 用线程启动服务（避免多进程残留问题）
    server = threading.Thread(target=lambda: app.run(host="0.0.0.0", port=5000))
    server.daemon = True  # 测试结束后自动终止线程
    server.start()
    time.sleep(2)  # 等待服务启动（CI 环境需稍长，避免连接失败）
    yield  # 测试执行期间保持服务运行


# 测试用例 1：正常场景 - 单个商品结算（你的原示例用例）
def test_checkout_single_item(flask_server):
    url = "http://127.0.0.1:5000/checkout"
    data = {"items": [{"price": 20, "quantity": 3}]}
    response = requests.post(url, json=data)

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["total"] == 60  # 20*3=60


# 测试用例 2：正常场景 - 多个商品结算
def test_checkout_multiple_items(flask_server):
    url = "http://127.0.0.1:5000/checkout"
    data = {
        "items": [
            {"price": 10.5, "quantity": 2},  # 21.0
            {"price": 30, "quantity": 1}  # 30.0
        ]
    }
    response = requests.post(url, json=data)

    assert response.status_code == 200
    assert response.json()["total"] == 51.0  # 21+30=51


# 测试用例 3：异常场景 - 空购物车
def test_checkout_empty_cart(flask_server):
    url = "http://127.0.0.1:5000/checkout"
    data = {"items": []}
    response = requests.post(url, json=data)

    assert response.status_code == 400
    assert response.json()["error"] == "empty cart"


# 测试用例 4：异常场景 - 非 JSON 格式请求
def test_checkout_invalid_json(flask_server):
    url = "http://127.0.0.1:5000/checkout"
    # 发送表单格式请求（非 JSON）
    response = requests.post(url, data={"items": [{"price": 20, "quantity": 1}]})

    assert response.status_code == 400
    assert "request must be JSON" in response.json()["error"]