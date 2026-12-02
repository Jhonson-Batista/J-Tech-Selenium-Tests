import random
import time

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


def tid(name):
    return (By.CSS_SELECTOR, f'[data-testid="{name}"]')


def imei_unico(longitud=15):
    """Genera un IMEI numérico distinto en cada ejecución (evita duplicados)."""
    base = str(int(time.time() * 1000))
    relleno = "".join(random.choice("0123456789") for _ in range(longitud))
    return (base + relleno)[-longitud:]


def escribir(driver, testid, texto):
    campo = driver.find_element(*tid(testid))
    campo.clear()
    campo.send_keys(str(texto))


def elegir_primera_marca(driver):
    # Las marcas se cargan de forma asíncrona desde la API
    WebDriverWait(driver, 10).until(
        lambda d: len(Select(d.find_element(*tid("producto-marca"))).options) > 1
    )
    Select(driver.find_element(*tid("producto-marca"))).select_by_index(1)


def llenar_formulario(driver, nombre="Samsung Galaxy S23", imei=None,
                      precio="850", stock="10", garantia="12"):
    imei = imei if imei is not None else imei_unico()
    escribir(driver, "producto-nombre", nombre)
    escribir(driver, "producto-imei", imei)
    escribir(driver, "producto-precio", precio)
    escribir(driver, "producto-stock", stock)
    escribir(driver, "producto-garantia", garantia)
    elegir_primera_marca(driver)
    return imei


def guardar(driver):
    driver.find_element(*tid("producto-guardar")).click()


def filas_tabla(driver):
    return len(driver.find_elements(By.CSS_SELECTOR, '[data-testid="producto-tabla"] tbody tr'))


# HU-2 · Camino feliz
def test_crear_producto_exitoso(sesion):
    driver = sesion
    imei = llenar_formulario(driver, nombre="Producto Selenium Feliz")
    guardar(driver)

    # El producto aparece en la tabla y el formulario se limpia
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(tid("producto-tabla"), imei)
    )
    assert driver.find_element(*tid("producto-nombre")).get_attribute("value") == ""
    assert not driver.find_elements(*tid("producto-error"))


# HU-2 · Prueba negativa
def test_crear_producto_campos_vacios(sesion):
    driver = sesion
    WebDriverWait(driver, 10).until(lambda d: len(
        Select(d.find_element(*tid("producto-marca"))).options) > 1)
    antes = filas_tabla(driver)

    guardar(driver)  # todo vacío

    error = WebDriverWait(driver, 10).until(EC.visibility_of_element_located(tid("producto-error")))
    assert "no se pudo guardar" in error.text.lower()
    assert filas_tabla(driver) == antes, "No debió crearse ningún producto"


# HU-2 · Prueba de límites (IMEI: 14 y 16 dígitos se rechazan, 15 se acepta)
@pytest.mark.parametrize("longitud, debe_guardar", [
    (14, False),
    (15, True),
    (16, False),
])
def test_crear_producto_limite_imei(sesion, longitud, debe_guardar):
    driver = sesion
    WebDriverWait(driver, 10).until(lambda d: len(
        Select(d.find_element(*tid("producto-marca"))).options) > 1)
    antes = filas_tabla(driver)

    imei = llenar_formulario(driver, nombre=f"Producto IMEI {longitud}", imei=imei_unico(longitud))
    guardar(driver)

    if debe_guardar:
        WebDriverWait(driver, 10).until(
            EC.text_to_be_present_in_element(tid("producto-tabla"), imei)
        )
        assert filas_tabla(driver) == antes + 1
    else:
        error = WebDriverWait(driver, 10).until(EC.visibility_of_element_located(tid("producto-error")))
        assert "imei" in error.text.lower()
        assert filas_tabla(driver) == antes