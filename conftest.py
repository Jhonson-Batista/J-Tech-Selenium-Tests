import os
from datetime import datetime

import shutil
import pytest
import pytest_html
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_URL = os.getenv("BASE_URL", "http://localhost:5173")
SHOTS_DIR = os.path.join(os.path.dirname(__file__), "reports", "screenshots")

def pytest_sessionstart(session):
    shutil.rmtree(SHOTS_DIR, ignore_errors=True)

@pytest.fixture
def base_url():
    return BASE_URL
    

@pytest.fixture
def driver():
    opts = Options()
    opts.add_argument("--start-maximized")
    d = webdriver.Chrome(options=opts)
    yield d
    d.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call":
        return
    drv = item.funcargs.get("driver")
    if not drv:
        return
    os.makedirs(SHOTS_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%H%M%S")
    drv.save_screenshot(os.path.join(SHOTS_DIR, f"{item.name}_{report.outcome}_{stamp}.png"))
    extras = getattr(report, "extras", [])
    extras.append(pytest_html.extras.png(drv.get_screenshot_as_base64()))
    report.extras = extras