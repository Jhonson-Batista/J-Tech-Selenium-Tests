import random
import time

import pytest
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


def ir_a_resumen(driver):
    esperar(driver).until(EC.element_to_be_clickable(tid("nav-resumen"))).click()
    esperar(driver).until(EC.visibility_of_element_located(tid("resumen-total-productos")))


def ir_a_productos(driver):
    esperar(driver).until(EC.element_to_be_clickable(tid("nav-productos"))).click()
    esperar(driver).until(EC.visibility_of_element_located(tid("producto-nombre")))


def total_productos(driver):
    return int(driver.find_element(*tid("resumen-total-productos")).text)


def crear_producto(driver, nombre, stock):
    """Crea un producto desde la vista Productos y espera a verlo en la tabla."""
    imei = imei_unico()
    escribir(driver, "producto-nombre", nombre)
    escribir(driver, "producto-imei", imei)
    escribir(driver, "producto-precio", "100")
    escribir(driver, "producto-stock", stock)
    escribir(driver, "producto-garantia", "12")
    esperar(driver).until(
        lambda d: len(Select(d.find_element(*tid("producto-marca"))).options) > 1
    )
    Select(driver.find_element(*tid("producto-marca"))).select_by_index(1)
    driver.find_element(*tid("producto-guardar")).click()
    esperar(driver).until(EC.text_to_be_present_in_element(tid("producto-tabla"), imei))
    return imei



def test_consultar_producto_creado_en_tabla_y_resumen(sesion):
    driver = sesion

    ir_a_resumen(driver)
    antes = total_productos(driver)

    ir_a_productos(driver)
    nombre = nombre_unico("Inventario")
    crear_producto(driver, nombre, stock=10)
    assert nombre in driver.find_element(*tid("producto-tabla")).text

    ir_a_resumen(driver)
    esperar(driver).until(lambda d: total_productos(d) == antes + 1)
    assert total_productos(driver) == antes + 1



def test_consultar_con_token_invalido_vuelve_al_login(driver, base_url):
    driver.get(base_url)
    esperar(driver).until(EC.visibility_of_element_located(tid("login-username")))

  
    driver.execute_script("localStorage.setItem('token', 'token-invalido');")
    driver.refresh()


    esperar(driver).until(EC.visibility_of_element_located(tid("login-username")))
    assert not driver.find_elements(*tid("resumen-total-productos")), "El Resumen no debe mostrarse"
    assert not driver.find_elements(*tid("producto-tabla")), "La tabla de productos no debe mostrarse"
    assert not driver.find_elements(*tid("nav-productos")), "El menú no debe mostrarse"



@pytest.mark.parametrize("stock, debe_estar", [
    (2, True),
    (3, False),
])
def test_stock_bajo_limite(sesion, stock, debe_estar):
    driver = sesion

    nombre = nombre_unico(f"Stock{stock}")
    crear_producto(driver, nombre, stock)

    ir_a_resumen(driver)
    panel = esperar(driver).until(EC.visibility_of_element_located(tid("resumen-stock-bajo")))

    if debe_estar:
        assert nombre in panel.text, f"El producto con stock {stock} debía aparecer en Stock bajo"
    else:
        assert nombre not in panel.text, f"El producto con stock {stock} NO debía aparecer en Stock bajo"