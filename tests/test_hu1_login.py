import os

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# Cambia estos valores o defínelos como variables de entorno TEST_USER / TEST_PASS
VALID_USER = os.getenv("TEST_USER", "admin")
VALID_PASS = os.getenv("TEST_PASS", "Admin123*")


def tid(name):
    return (By.CSS_SELECTOR, f'[data-testid="{name}"]')


def abrir_login(driver, base_url):
    driver.get(base_url)
    WebDriverWait(driver, 10).until(EC.visibility_of_element_located(tid("login-username")))


def escribir(driver, testid, texto):
    campo = driver.find_element(*tid(testid))
    campo.clear()
    campo.send_keys(texto)
    return campo


def enviar(driver):
    driver.find_element(*tid("login-submit")).click()


def get_token(driver):
    return driver.execute_script("return localStorage.getItem('token');")


# HU-1 · Camino feliz
def test_login_exitoso(driver, base_url):
    abrir_login(driver, base_url)
    escribir(driver, "login-username", VALID_USER)
    escribir(driver, "login-password", VALID_PASS)
    enviar(driver)

    # El formulario de login desaparece al entrar
    WebDriverWait(driver, 10).until(EC.invisibility_of_element_located(tid("login-submit")))
    assert get_token(driver), "No se guardó el token en localStorage"


# HU-1 · Prueba negativa
def test_login_credenciales_invalidas(driver, base_url):
    abrir_login(driver, base_url)
    escribir(driver, "login-username", "usuario_inexistente")
    escribir(driver, "login-password", "clave_incorrecta")
    enviar(driver)

    error = WebDriverWait(driver, 10).until(EC.visibility_of_element_located(tid("login-error")))
    assert "conectar" not in error.text.lower(), f"La API no respondió: {error.text}"
    assert driver.find_element(*tid("login-submit")).is_displayed()
    assert get_token(driver) is None


# HU-1 · Prueba de límites
def test_login_limite_maximo_caracteres(driver, base_url):
    abrir_login(driver, base_url)
    largo = "a" * 60  # el input permite máximo 50

    user = escribir(driver, "login-username", largo)
    pwd = escribir(driver, "login-password", largo)

    # El campo corta en 50 caracteres
    assert len(user.get_attribute("value")) == 50
    assert len(pwd.get_attribute("value")) == 50

    # Con 50 caracteres de credenciales inválidas, el sistema las rechaza sin romperse
    enviar(driver)
    error = WebDriverWait(driver, 10).until(EC.visibility_of_element_located(tid("login-error")))
    assert "conectar" not in error.text.lower(), f"La API no respondió: {error.text}"
    assert get_token(driver) is None