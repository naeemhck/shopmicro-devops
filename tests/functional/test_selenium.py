"""Selenium functional tests against the deployed ShopMicro frontend.

Local:   BASE_URL=http://localhost:5000 pytest tests/functional -v
Jenkins: BASE_URL=http://frontend-test:5000 (resolved inside the Docker
         network by the Selenium container) with SELENIUM_REMOTE_URL set.
"""
import os

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE = os.environ.get("BASE_URL", "http://localhost:5000")


def wait(driver, condition, timeout=10):
    return WebDriverWait(driver, timeout).until(condition)


def test_home_page_title(driver):
    driver.get(BASE)
    assert "ShopMicro" in driver.title
    assert driver.find_element(By.ID, "title").text == "ShopMicro Store"


def test_load_products_workflow(driver):
    driver.get(BASE)
    driver.find_element(By.ID, "load-products").click()
    items = wait(driver, lambda d: d.find_elements(By.CSS_SELECTOR, "#products li")
                 if len(d.find_elements(By.CSS_SELECTOR, "#products li")) == 3 else False)
    names = [li.text for li in items]
    assert any("Wireless Mouse" in n for n in names)
    assert any("Mechanical Keyboard" in n for n in names)


def test_place_order_workflow(driver):
    """Key user workflow: browse, choose a product, place an order, see total."""
    driver.get(BASE)
    driver.find_element(By.ID, "load-products").click()
    wait(driver, EC.presence_of_element_located((By.CSS_SELECTOR, "#products li")))
    pid = driver.find_element(By.ID, "product-id")
    pid.clear(); pid.send_keys("2")            # Mechanical Keyboard, Rs 8500
    qty = driver.find_element(By.ID, "quantity")
    qty.clear(); qty.send_keys("2")
    driver.find_element(By.ID, "place-order").click()
    result = wait(driver, lambda d: d.find_element(By.ID, "order-result")
                  if "Order placed" in d.find_element(By.ID, "order-result").text else False)
    assert "Mechanical Keyboard" in result.text
    assert "17000" in result.text              # 8500 x 2


def test_invalid_order_is_rejected(driver):
    driver.get(BASE)
    pid = driver.find_element(By.ID, "product-id")
    pid.clear(); pid.send_keys("999")          # product does not exist
    driver.find_element(By.ID, "place-order").click()
    result = wait(driver, lambda d: d.find_element(By.ID, "order-result")
                  if "Order failed" in d.find_element(By.ID, "order-result").text else False)
    assert "product not found" in result.text
