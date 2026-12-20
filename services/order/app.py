import os, sqlite3, time
import requests
from flask import Flask, jsonify, request
app = Flask(__name__)
START = time.time(); REQ = {"count": 0}
DB_PATH = os.environ.get("DB_PATH", "/data/orders.db")
PRODUCT_URL = os.environ.get("PRODUCT_URL", "http://product-service:5001")
def db():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    conn = sqlite3.connect(DB_PATH); conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER, product_name TEXT, quantity INTEGER, total REAL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    return conn
@app.before_request
def count(): REQ["count"] += 1
@app.get("/health")
def health(): return jsonify(status="ok", service="order-service")
@app.post("/orders")
def create_order():
    data = request.get_json(force=True)
    pid, qty = int(data["product_id"]), int(data.get("quantity", 1))
    if qty <= 0: return jsonify(error="quantity must be positive"), 400
    r = requests.get(f"{PRODUCT_URL}/products/{pid}", timeout=5)
    if r.status_code != 200: return jsonify(error="product not found"), 404
    p = r.json(); total = p["price"] * qty
    conn = db()
    cur = conn.execute("INSERT INTO orders(product_id,product_name,quantity,total) VALUES(?,?,?,?)", (pid, p["name"], qty, total))
    conn.commit(); oid = cur.lastrowid; conn.close()
    return jsonify(id=oid, product_id=pid, product_name=p["name"], quantity=qty, total=total), 201
@app.get("/orders")
def list_orders():
    conn = db(); rows = [dict(r) for r in conn.execute("SELECT * FROM orders ORDER BY id DESC")]
    conn.close(); return jsonify(rows)
@app.get("/metrics")
def metrics():
    body = ("# HELP http_requests_total Total HTTP requests\n# TYPE http_requests_total counter\n"
            f'http_requests_total{{service="order-service"}} {REQ["count"]}\n'
            "# HELP uptime_seconds Service uptime\n# TYPE uptime_seconds gauge\n"
            f'uptime_seconds{{service="order-service"}} {time.time()-START:.1f}\n')
    return body, 200, {"Content-Type": "text/plain; version=0.0.4"}
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5002)))
