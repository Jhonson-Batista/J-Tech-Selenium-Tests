import random
import time

import pytest
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


COL_NOMBRE, COL_IMEI, COL_PRECIO, COL_STOCK, COL_GARANTIA = 1, 2, 3, 4, 5


def tid(name):
    return (By.CSS_SELECTOR, f'[data-testid="{name}"]')


def esperar(driver, segundos=10):
    return WebDriverWait(
        driver, segundos,
        ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
    )


def imei_unico(longitud=15):
    base = str(int(time.time() * 1000))
    relleno = "".join(random.choice("0123456789") for _ in range(longitud))
    return (base + relleno)[-longitud:]


def nombre_unico(prefijo):
    return f"{prefijo}-{time.strftime('%H%M%S')}"


def escribir(driver, testid, texto):
    campo = driver.find_element(*tid(testid))
    campo.clear()
    campo.send_keys(str(texto))


def reemplazar(driver, testid, texto):
    """Reemplaza el contenido de un campo que ya tiene valor (formulario en edición)."""
    campo = driver.find_element(*tid(testid))
    campo.click()
    campo.send_keys(Keys.CONTROL, "a")
    campo.send_keys(Keys.DELETE)
    campo.send_keys(str(texto))


def fila(driver, imei):
    return driver.find_element(
        By.XPATH, f'//tr[@data-testid="producto-fila"][contains(., "{imei}")]'
    )


def celdas(driver, imei):
    """Textos de las 6 primeras celdas de la fila del producto."""
    return [c.text for c in fila(driver, imei).find_elements(By.TAG_NAME, "td")][:6]


def crear_producto(driver, nombre, precio="100", stock="10", garantia="12"):
    imei = imei_unico()
    escribir(driver, "producto-nombre", nombre)
    escribir(driver, "producto-imei", imei)
    escribir(driver, "producto-precio", precio)
    escribir(driver, "producto-stock", stock)
    escribir(driver, "producto-garantia", garantia)
    esperar(driver).until(
        lambda d: len(Select(d.find_element(*tid("producto-marca"))).options) > 1
    )
    Select(driver.find_element(*tid("producto-marca"))).select_by_index(1)
    driver.find_element(*tid("producto-guardar")).click()
    esperar(driver).until(EC.text_to_be_present_in_element(tid("producto-tabla"), imei))
    return imei


def iniciar_edicion(driver, imei):
    fila(driver, imei).find_element(*tid("producto-editar")).click()
    esperar(driver).until(EC.text_to_be_present_in_element(tid("producto-guardar"), "Actualizar"))


def recargar_productos(driver, imei):
    """Recarga la página (la sesión sigue activa) y vuelve a Productos: confirma lo guardado en el servidor."""
    driver.refresh()
    esperar(driver).until(EC.element_to_be_clickable(tid("nav-productos"))).click()
    esperar(driver).until(lambda d: fila(d, imei))



def test_editar_precio_se_refleja_en_tabla(sesion):
    driver = sesion
    imei = crear_producto(driver, nombre_unico("Editar"), precio="100")

    iniciar_edicion(driver, imei)
    assert driver.find_element(*tid("producto-cancelar")).is_displayed()
    reemplazar(driver, "producto-precio", "250")
    driver.find_element(*tid("producto-guardar")).click()

    esperar(driver).until(lambda d: celdas(d, imei)[COL_PRECIO] == "250")
    assert celdas(driver, imei)[COL_PRECIO] == "250"
    assert driver.find_element(*tid("producto-nombre")).get_attribute("value") == ""


@pytest.mark.parametrize("campo, valor", [
    ("producto-garantia", "0"),
    ("producto-imei", imei_unico(14)),
])
def test_editar_con_datos_invalidos_conserva_valor(sesion, campo, valor):
    driver = sesion
    imei = crear_producto(driver, nombre_unico("EditarNeg"))
    originales = celdas(driver, imei)

    iniciar_edicion(driver, imei)
    reemplazar(driver, campo, valor)
    driver.find_element(*tid("producto-guardar")).click()

    error = esperar(driver).until(EC.visibility_of_element_located(tid("producto-error")))
    assert "no se pudo guardar" in error.text.lower()
    assert celdas(driver, imei) == originales

    recargar_productos(driver, imei)
    assert celdas(driver, imei) == originales


@pytest.mark.parametrize("campo, valor, columna, debe_aceptar", [
    ("producto-garantia", "60", COL_GARANTIA, True),
    ("producto-garantia", "61", COL_GARANTIA, False),
    ("producto-stock", "0", COL_STOCK, True),
])
def test_editar_limites(sesion, campo, valor, columna, debe_aceptar):
    driver = sesion
    imei = crear_producto(driver, nombre_unico("EditarLim"))
    originales = celdas(driver, imei)

    iniciar_edicion(driver, imei)
    reemplazar(driver, campo, valor)
    driver.find_element(*tid("producto-guardar")).click()

    if debe_aceptar:
        esperar(driver).until(lambda d: celdas(d, imei)[columna] == valor)
        assert celdas(driver, imei)[columna] == valor
        assert not driver.find_elements(*tid("producto-error"))
    else:
        error = esperar(driver).until(EC.visibility_of_element_located(tid("producto-error")))
        assert "no se pudo guardar" in error.text.lower()
        assert celdas(driver, imei) == originales
        recargar_productos(driver, imei)
        assert celdas(driver, imei) == originales



def test_cancelar_edicion_no_guarda_cambios(sesion):
    driver = sesion
    imei = crear_producto(driver, nombre_unico("EditarCanc"), precio="100")
    originales = celdas(driver, imei)

    iniciar_edicion(driver, imei)
    reemplazar(driver, "producto-precio", "999")
    driver.find_element(*tid("producto-cancelar")).click()

    esperar(driver).until(lambda d: d.find_element(*tid("producto-nombre")).get_attribute("value") == "")
    assert celdas(driver, imei) == originales

    recargar_productos(driver, imei)
    assert celdas(driver, imei) == originales
