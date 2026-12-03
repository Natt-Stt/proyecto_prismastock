# Instrucciones para agentes de IA · PrismaStock

Proyecto universitario (ramo Funciones y Matrices, MVFM01): control y proyección de inventario
para pequeños negocios. Python, con versión web (Streamlit) y versión por consola.
El README.md explica el proyecto para personas; este archivo es para el agente.

## Instalar y ejecutar

En Windows, usar `py` (no `python`, que puede abrir la Microsoft Store).

```bash
py -m pip install -r requirements.txt   # repetir después de cada git pull
py -m streamlit run app.py              # web, en http://localhost:8501
py prismastock.py                       # consola
py -m unittest                          # pruebas: deben pasar todas antes de un commit
```

- Si la web muestra `ModuleNotFoundError: openpyxl` (u otro módulo), falta reinstalar con el
  primer comando.
- Si la web muestra `ImportError` de una función que sí existe, el servidor de Streamlit tiene en
  memoria una versión vieja de `prismastock.py`: detenerlo (Ctrl+C) y volver a iniciarlo.

## Archivos

| Archivo | Contenido |
|---|---|
| `prismastock.py` | Funciones matemáticas (sin dependencias) y versión por consola |
| `app.py` | Versión web; usa las funciones de `prismastock.py` |
| `database.py` | Catálogo de productos en SQLite (`prismastock.db`, no se versiona) |
| `exportar.py` | Resumen descargable en Excel con formato (openpyxl) |
| `test_*.py` | Pruebas con `unittest`; `test_app.py` abre la web sin navegador (AppTest) |

## Reglas que el código debe mantener

- Los cálculos van en `prismastock.py`, no en `app.py`. Web y consola usan las mismas funciones.
- Fórmulas del ramo: Mf = Mi − Mv + Mr; c = ventas / días; I(t) = Mf − c·t;
  t = (Mf − Imin) / c. Si se cambian, avisar: el informe del ramo las describe.
- El stock nunca queda negativo. La reposición de un día se suma antes de las ventas de ese día.
- Códigos y nombres de producto sin repetir; stocks enteros ≥ 0; stock óptimo > mínimo.
- En la web, una celda vacía de movimientos cuenta como 0.
- El Excel usa letra grande (14) a propósito: lo lee una persona mayor. No achicarla.
- Textos de la interfaz en español de Chile.

## Forma de trabajar

- Es un repositorio compartido por tres integrantes: antes de cambiar algo, `git pull`.
- **No hacer commit ni push sin permiso explícito** de quien pide el cambio.
- Cada corrección o función nueva lleva su prueba en el `test_*.py` que corresponda.
- No subir `prismastock.db`, `.env` ni carpetas `__pycache__` (ya están en `.gitignore`).
- Si se agrega una dependencia, sumarla a `requirements.txt` con rango de versión y avisar que hay
  que reinstalar.
