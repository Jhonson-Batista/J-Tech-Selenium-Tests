import random
import time

from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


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


def xpath_fila(imei):
    return f'//tr[@data-testid="producto-fila"][contains(., "{imei}")]'


def fila(driver, imei):
    return driver.find_element(By.XPATH, xpath_fila(imei))


def no_existe(driver, imei):
    return not driver.find_elements(By.XPATH, xpath_fila(imei))


def crear_producto(driver, nombre):
    imei = imei_unico()
    escribir(driver, "producto-nombre", nombre)
    escribir(driver, "producto-imei", imei)
    escribir(driver, "producto-precio", "100")
    escribir(driver, "producto-stock", "10")
    escribir(driver, "producto-garantia", "12")
    esperar(driver).until(
        lambda d: len(Select(d.find_element(*tid("producto-marca"))).options) > 1
    )
    Select(driver.find_element(*tid("producto-marca"))).select_by_index(1)
    driver.find_element(*tid("producto-guardar")).click()
    esperar(driver).until(EC.text_to_be_present_in_element(tid("producto-tabla"), imei))
    return imei


def eliminar(driver, imei, confirmar=True):
    """Pulsa Eliminar, responde el window.confirm y devuelve el texto del aviso."""
    esperar(driver).until(lambda d: fila(d, imei)).find_element(*tid("producto-eliminar")).click()
    alerta = WebDriverWait(driver, 10).until(EC.alert_is_present())
    texto = alerta.text
    if confirmar:
        alerta.accept()
    else:
        alerta.dismiss()
    return texto


def ir_a_resumen(driver):
    esperar(driver).until(EC.element_to_be_clickable(tid("nav-resumen"))).click()
    esperar(driver).until(EC.visibility_of_element_located(tid("resumen-total-productos")))


def ir_a_productos(driver):
    esperar(driver).until(EC.element_to_be_clickable(tid("nav-productos"))).click()
    esperar(driver).until(EC.visibility_of_element_located(tid("producto-nombre")))


def total_productos(driver):
    return int(driver.find_element(*tid("resumen-total-productos")).text)


def recargar_productos(driver, imei_referencia):
    """Recarga la página (la sesión sigue activa) y vuelve a Productos.

    Espera a que aparezca un producto de referencia para asegurar que la
    tabla ya cargó los datos del servidor antes de comprobar ausencias.
    """
    driver.refresh()
    esperar(driver).until(EC.element_to_be_clickable(tid("nav-productos"))).click()
    esperar(driver).until(lambda d: fila(d, imei_referencia))


# HU-5 · TC-13 · Camino feliz
def test_eliminar_confirmando_desaparece_tras_recargar(sesion):
    driver = sesion
    nombre = nombre_unico("Eliminar")
    imei = crear_producto(driver, nombre)
    imei_ref = crear_producto(driver, nombre_unico("Referencia"))  # sigue en la tabla; confirma que la recarga cargó datos

    aviso = eliminar(driver, imei, confirmar=True)
    assert nombre in aviso, f"El aviso debía mencionar el producto: {aviso}"

    esperar(driver).until(lambda d: no_existe(d, imei))
    assert no_existe(driver, imei)

    # Sigue ausente tras recargar la página
    recargar_productos(driver, imei_ref)
    assert no_existe(driver, imei), "El producto reapareció tras recargar"

    eliminar(driver, imei_ref, confirmar=True)  # limpieza


# HU-5 · TC-14 · Prueba negativa (cancelar la confirmación)
def test_cancelar_confirmacion_conserva_producto(sesion):
    driver = sesion
    nombre = nombre_unico("NoEliminar")
    imei = crear_producto(driver, nombre)

    aviso = eliminar(driver, imei, confirmar=False)
    assert nombre in aviso

    assert fila(driver, imei).is_displayed(), "El producto debía permanecer en la tabla"

    recargar_productos(driver, imei)
    assert not no_existe(driver, imei), "El producto debía seguir existiendo tras recargar"

    eliminar(driver, imei, confirmar=True)  # limpieza


# HU-5 · TC-15 · Prueba de límites (el contador del Resumen baja exactamente en 1)
def test_eliminar_baja_contador_resumen_en_uno(sesion):
    driver = sesion
    imei = crear_producto(driver, nombre_unico("Contador"))

    ir_a_resumen(driver)
    antes = total_productos(driver)

    ir_a_productos(driver)
    eliminar(driver, imei, confirmar=True)
    esperar(driver).until(lambda d: no_existe(d, imei))

    ir_a_resumen(driver)
    esperar(driver).until(lambda d: total_productos(d) == antes - 1)
    assert total_productos(driver) == antes - 1