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
    return """<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>ShopMicro</title><style>
    *{box-sizing:border-box;margin:0;font-family:Inter,system-ui,-apple-system,sans-serif}
    body{background:#0f172a;color:#e2e8f0;min-height:100vh}
    header{background:linear-gradient(120deg,#0f172a,#134e4a);padding:44px 24px 36px;text-align:center;border-bottom:3px solid #14b8a6}
    header h1{font-size:42px;letter-spacing:-.02em;color:#fff}
    header h1 span{color:#2dd4bf}
    header p{color:#94a3b8;margin-top:8px;font-size:15px}
    .badges{margin-top:16px;display:flex;gap:8px;justify-content:center;flex-wrap:wrap}
    .badges span{background:rgba(20,184,166,.14);color:#5eead4;border:1px solid rgba(45,212,191,.35);padding:4px 12px;border-radius:99px;font-size:12px;font-weight:600}
    main{max-width:980px;margin:0 auto;padding:32px 20px 56px}
    .row{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px}
    h2{font-size:22px;color:#fff}
    button{background:#14b8a6;color:#04211d;border:0;padding:11px 22px;border-radius:99px;font-weight:700;font-size:14px;cursor:pointer;transition:.15s}
    button:hover{background:#2dd4bf;transform:translateY(-1px)}
    #products{list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}
    #products li{background:#1e293b;border:1px solid #334155;border-radius:16px;padding:22px;transition:.15s}
    #products li:hover{border-color:#14b8a6;transform:translateY(-2px)}
    .picon{font-size:34px;margin-bottom:12px}
    .pname{font-size:18px;font-weight:700;color:#fff}
    .pid{font-size:12px;color:#64748b;text-transform:uppercase;letter-spacing:.1em;margin-top:3px}
    .price{font-size:24px;font-weight:800;color:#2dd4bf;margin-top:14px}
    .order{background:#1e293b;border:1px solid #334155;border-radius:16px;padding:24px;margin-top:36px}
    .order form{display:flex;gap:14px;flex-wrap:wrap;align-items:end;margin-top:16px}
    label{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#94a3b8;display:flex;flex-direction:column;gap:7px}
    input{background:#0f172a;border:1px solid #334155;color:#fff;border-radius:10px;padding:11px 14px;font-size:15px;width:150px}
    input:focus{outline:2px solid #14b8a6;border-color:transparent}
    #order-result{margin-top:16px;font-size:15px;min-height:22px}
    .ok{color:#4ade80;font-weight:700}.err{color:#f87171;font-weight:700}
    footer{text-align:center;color:#475569;font-size:13px;padding:24px}
    </style></head><body>
    <header><h1 id="title">ShopMicro Store</h1>
    <p>Microservices demo running on Kubernetes, monitored by Prometheus &amp; Grafana</p>
    <div class="badges"><span>Frontend</span><span>Product Service</span><span>Order Service</span><span>PostgreSQL</span><span>Jenkins CI/CD</span></div></header>
    <main>
    <div class="row"><h2>Products</h2><button id="load-products" onclick="load()">Load Products</button></div>
    <ul id="products"></ul>
    <section class="order"><h2>Place Order</h2>
    <form onsubmit="event.preventDefault();order()">
    <label>Product ID <input id="product-id" type="number" value="1" min="1"></label>
    <label>Quantity <input id="quantity" type="number" value="1" min="1"></label>
    <button id="place-order" type="submit">Place Order</button></form>
    <p id="order-result"></p></section>
    </main><footer>ShopMicro DevOps Lab &middot; Docker &middot; Kubernetes &middot; Jenkins &middot; Prometheus &middot; Grafana</footer>
    <script>
    const icons={1:'🖱️',2:'⌨️',3:'🔌'};
    async function load(){const r=await fetch('/api/products');const d=await r.json();
    document.getElementById('products').innerHTML=d.map(p=>
      '<li><div class="picon">'+(icons[p.id]||'📦')+'</div><div class="pname">'+p.name+'</div>'+
      '<div class="pid">Product #'+p.id+'</div><div class="price">Rs '+p.price.toLocaleString()+'</div></li>').join('');}
    async function order(){const body={product_id:+document.getElementById('product-id').value,
      quantity:+document.getElementById('quantity').value};
      const r=await fetch('/api/orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
      const d=await r.json();const el=document.getElementById('order-result');
      el.className=r.ok?'ok':'err';
      el.textContent=r.ok?'✓ Order placed: #'+d.id+' '+d.product_name+' x'+d.quantity+' = Rs '+d.total.toLocaleString()
        :'Order failed: '+(d.error||r.status);}
    load();
    </script></body></html>"""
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
