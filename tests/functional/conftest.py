"""Selenium fixtures: local headless Chrome, or a remote Selenium container
when SELENIUM_REMOTE_URL is set (used by the Jenkins functional stage).
A screenshot is saved to screenshots/<test>.png whenever a test fails."""
import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)


@pytest.fixture
def driver(request):
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    remote = os.environ.get("SELENIUM_REMOTE_URL")
    if remote:
        d = webdriver.Remote(command_executor=remote, options=opts)
    else:
        if os.environ.get("CHROME_BINARY"):
            opts.binary_location = os.environ["CHROME_BINARY"]
        d = webdriver.Chrome(options=opts)
    d.set_page_load_timeout(30)
    yield d
    rep = getattr(request.node, "rep_call", None)
    if rep is not None and rep.failed:
        os.makedirs("screenshots", exist_ok=True)
        d.save_screenshot(f"screenshots/{request.node.name}.png")
    d.quit()
