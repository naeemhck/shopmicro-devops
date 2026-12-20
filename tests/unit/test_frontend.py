from conftest import load
fe = load("frontend_app", "../../services/frontend/app.py")
from unittest.mock import patch, MagicMock
c = fe.app.test_client()
def test_health(): assert c.get("/health").json["status"] == "ok"
def test_home_page():
    r = c.get("/"); assert r.status_code == 200 and b"ShopMicro" in r.data
def test_api_products_proxies():
    m = MagicMock(); m.status_code = 200; m.json.return_value = [{"id": 1, "name": "Wireless Mouse"}]
    with patch.object(fe.requests, "get", return_value=m):
        assert c.get("/api/products").json[0]["name"] == "Wireless Mouse"
def test_metrics(): assert b"http_requests_total" in c.get("/metrics").data
