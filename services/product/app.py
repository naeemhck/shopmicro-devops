import os, time
from flask import Flask, jsonify, request
app = Flask(__name__)
START = time.time(); REQ = {"count": 0}
PRODUCTS = [
    {"id": 1, "name": "Wireless Mouse", "price": 2500, "stock": 40},
    {"id": 2, "name": "Mechanical Keyboard", "price": 8500, "stock": 25},
    {"id": 3, "name": "USB-C Hub", "price": 4200, "stock": 60},
]
@app.before_request
def count():
    REQ["count"] += 1
@app.get("/health")
def health(): return jsonify(status="ok", service="product-service")
@app.get("/products")
def products(): return jsonify(PRODUCTS)
@app.get("/products/<int:pid>")
def product(pid):
    for p in PRODUCTS:
        if p["id"] == pid: return jsonify(p)
    return jsonify(error="product not found"), 404
@app.get("/metrics")
def metrics():
    body = ("# HELP http_requests_total Total HTTP requests\n"
            "# TYPE http_requests_total counter\n"
            f'http_requests_total{{service="product-service"}} {REQ["count"]}\n'
            "# HELP uptime_seconds Service uptime\n# TYPE uptime_seconds gauge\n"
            f'uptime_seconds{{service="product-service"}} {time.time()-START:.1f}\n')
    return body, 200, {"Content-Type": "text/plain; version=0.0.4"}
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5001)))
