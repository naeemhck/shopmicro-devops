from locust import HttpUser, task, between
class ShopUser(HttpUser):
    wait_time = between(0.5, 2)
    @task(3)
    def browse_products(self): self.client.get("/api/products")
    @task(1)
    def place_order(self): self.client.post("/api/orders", json={"product_id": 1, "quantity": 1})
    @task(1)
    def home(self): self.client.get("/")
