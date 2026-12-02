# J-Tech · Pruebas automatizadas con Selenium

Pruebas automatizadas (Python + Selenium + pytest) sobre la aplicación **J-Tech – Control de Inventario**
(React + API .NET). Tarea 4 · Pruebas Automatizadas.

## Qué se automatiza

Inicio de sesión y CRUD de productos, con **camino feliz, prueba negativa y prueba de límites** por cada historia de usuario.

| HU | Historia | Casos de prueba | Archivo |
|----|----------|-----------------|---------|
| HU-1 (SCRUM-1) | Iniciar sesión | TC-01 a TC-03 | `tests/test_hu1_login.py` |
| HU-2 (SCRUM-2) | Crear producto | TC-04 a TC-06 | `tests/test_hu2_crear_producto.py` |
| HU-3 (SCRUM-5) | Consultar inventario | TC-07 a TC-09 | `tests/test_hu3_consultar_inventario.py` |
| HU-4 (SCRUM-6) | Editar producto | TC-10 a TC-12 (+ cancelar edición) | `tests/test_hu4_editar_producto.py` |
| HU-5 (SCRUM-7) | Eliminar producto | TC-13 a TC-15 | `tests/test_hu5_eliminar_producto.py` |

Total: 22 pruebas. Las historias, con sus criterios de aceptación y rechazo, están documentadas en el tablero de Jira.

## Requisitos

- Python 3.10 o superior
- Google Chrome instalado
- La aplicación en ejecución:
  - Frontend: `http://localhost:5173`
  - API: `http://localhost:64075`

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución

Todas las pruebas, generando el reporte HTML:

```bash
pytest tests --html=reports/reporte.html --self-contained-html
```

Una sola historia:

```bash
pytest tests/test_hu4_editar_producto.py --html=reports/reporte.html --self-contained-html
```

## Configuración opcional

Se puede cambiar con variables de entorno (hay valores por defecto en `conftest.py`):

| Variable | Uso |
|----------|-----|
| `BASE_URL` | URL del frontend (por defecto `http://localhost:5173`) |
| `TEST_USER` | Usuario de prueba |
| `TEST_PASS` | Contraseña de prueba |

## Reporte y capturas

- `reports/reporte.html`: reporte con el resultado de cada prueba y su captura de pantalla incrustada.
- `reports/screenshots/`: capturas automáticas de cada escenario (se regeneran en cada ejecución).

## Estructura

```
├── conftest.py          # driver, login reutilizable (fixture "sesion") y capturas automáticas
├── requirements.txt
├── reports/
│   └── reporte.html
└── tests/
    ├── test_hu1_login.py
    ├── test_hu2_crear_producto.py
    ├── test_hu3_consultar_inventario.py
    ├── test_hu4_editar_producto.py
    └── test_hu5_eliminar_producto.py
```

Los elementos de la interfaz se localizan con atributos `data-testid`, y todas las esperas son explícitas (`WebDriverWait`).
