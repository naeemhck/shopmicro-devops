from conftest import load
mod = load("product_app", "../../services/product/app.py")
c = mod.app.test_client()
def test_health(): assert c.get("/health").json["status"] == "ok"
def test_products_list():
    r = c.get("/products"); assert r.status_code == 200 and len(r.json) == 3
def test_product_by_id(): assert c.get("/products/1").json["name"] == "Wireless Mouse"
def test_product_not_found(): assert c.get("/products/999").status_code == 404
def test_metrics(): assert b"http_requests_total" in c.get("/metrics").data
