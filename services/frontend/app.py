import os, time
import requests
from flask import Flask, jsonify, request
app = Flask(__name__)
START = time.time(); REQ = {"count": 0}
PRODUCT_URL = os.environ.get("PRODUCT_URL", "http://product-service:5001")
ORDER_URL = os.environ.get("ORDER_URL", "http://order-service:5002")
@app.before_request
def count(): REQ["count"] += 1
@app.get("/health")
def health(): return jsonify(status="ok", service="frontend-service")
@app.get("/")
def home():
    return """<!doctype html><html><head><title>ShopMicro</title></head><body>
    <h1 id="title">ShopMicro Store</h1><p>Microservices demo: frontend + product + order + database</p>
    <button id="load-products" onclick="load()">Load Products</button>
    <ul id="products"></ul>
    <h2>Place Order</h2>
    <label>Product ID <input id="product-id" type="number" value="1"></label>
    <label>Quantity <input id="quantity" type="number" value="1"></label>
    <button id="place-order" onclick="order()">Place Order</button>
    <p id="order-result"></p>
    <script>async function load(){const r=await fetch('/api/products');const d=await r.json();
    document.getElementById('products').innerHTML=d.map(p=>'<li>'+p.id+'. '+p.name+' - Rs '+p.price+'</li>').join('');}
    async function order(){const body={product_id:+document.getElementById('product-id').value,
      quantity:+document.getElementById('quantity').value};
      const r=await fetch('/api/orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
      const d=await r.json();
      document.getElementById('order-result').textContent=r.ok?
        'Order placed: #'+d.id+' '+d.product_name+' x'+d.quantity+' = Rs '+d.total:
        'Order failed: '+(d.error||r.status);}</script>
    </body></html>"""
@app.get("/api/products")
def api_products():
    r = requests.get(f"{PRODUCT_URL}/products", timeout=5); return jsonify(r.json()), r.status_code
@app.post("/api/orders")
def api_orders():
    r = requests.post(f"{ORDER_URL}/orders", json=request.get_json(force=True), timeout=5)
    return jsonify(r.json()), r.status_code
@app.get("/api/orders")
def api_list_orders():
    r = requests.get(f"{ORDER_URL}/orders", timeout=5); return jsonify(r.json()), r.status_code
@app.get("/metrics")
def metrics():
    body = ("# HELP http_requests_total Total HTTP requests\n# TYPE http_requests_total counter\n"
            f'http_requests_total{{service="frontend-service"}} {REQ["count"]}\n'
            "# HELP uptime_seconds Service uptime\n# TYPE uptime_seconds gauge\n"
            f'uptime_seconds{{service="frontend-service"}} {time.time()-START:.1f}\n')
    return body, 200, {"Content-Type": "text/plain; version=0.0.4"}
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
