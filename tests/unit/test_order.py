import os, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "orders.db")
from conftest import load
order_app = load("order_app", "../../services/order/app.py")
from unittest.mock import patch, MagicMock
c = order_app.app.test_client()
def mock_product():
    m = MagicMock(); m.status_code = 200
    m.json.return_value = {"id": 1, "name": "Wireless Mouse", "price": 2500}
    return m
def test_health(): assert c.get("/health").json["status"] == "ok"
def test_create_order_total():
    with patch.object(order_app.requests, "get", return_value=mock_product()):
        r = c.post("/orders", json={"product_id": 1, "quantity": 2})
    assert r.status_code == 201 and r.json["total"] == 5000
def test_order_persisted():
    assert len(c.get("/orders").json) >= 1
def test_invalid_quantity():
    assert c.post("/orders", json={"product_id": 1, "quantity": 0}).status_code == 400
def test_metrics(): assert b"http_requests_total" in c.get("/metrics").data
