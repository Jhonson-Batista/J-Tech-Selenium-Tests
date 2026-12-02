import os
import shutil
from datetime import datetime

import pytest
import pytest_html
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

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


@pytest.fixture
def sesion(driver, base_url):
    """Abre la app, inicia sesión y navega a la vista de Productos."""
    user = os.getenv("TEST_USER", "admin")
    pwd = os.getenv("TEST_PASS", "Admin123*")

    def tid(name):
        return (By.CSS_SELECTOR, f'[data-testid="{name}"]')

    driver.get(base_url)
    WebDriverWait(driver, 10).until(EC.visibility_of_element_located(tid("login-username")))
    driver.find_element(*tid("login-username")).send_keys(user)
    driver.find_element(*tid("login-password")).send_keys(pwd)
    driver.find_element(*tid("login-submit")).click()

    # Tras el login la app muestra "Resumen": hay que ir a Productos
    WebDriverWait(driver, 10).until(EC.element_to_be_clickable(tid("nav-productos"))).click()
    WebDriverWait(driver, 10).until(EC.visibility_of_element_located(tid("producto-nombre")))
    return driver


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    # Captura al terminar la prueba, o si falla el setup (por ejemplo el login)
    if not (report.when == "call" or (report.when == "setup" and report.failed)):
        return
    drv = item.funcargs.get("driver")
    if not drv:
        return
    os.makedirs(SHOTS_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%H%M%S")
    estado = report.outcome if report.when == "call" else "setup_failed"
    drv.save_screenshot(os.path.join(SHOTS_DIR, f"{item.name}_{estado}_{stamp}.png"))
    extras = getattr(report, "extras", [])
    extras.append(pytest_html.extras.png(drv.get_screenshot_as_base64()))
    report.extras = extras