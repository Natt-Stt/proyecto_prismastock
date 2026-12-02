# PrismaStock

Sistema inteligente de control y proyección de inventario para pequeños negocios.

**Asignatura:** Funciones y Matrices (MVFM01) – Proyecto ABPro
**Integrantes:** Natalia Martínez, Anahí Vargas, Natalia Trejo

## Nociones matemáticas

1. **Matrices:** V (ventas) y R (reposiciones), de dimensión productos × días. Además, vectores columna Mi, Mv, Mr y Mf.
2. **Sumatoria:** Mv[i] = suma de V[i][j] para j = 1..días
3. **Suma y resta de matrices:** Mf = Mi − Mv + Mr
4. **Promedio:** c = ventas acumuladas / número de días
5. **Función afín:** I(t) = Mf − c·t (recta decreciente). Despeje: t = (Mf − Imin) / c

## Instalación

```bash
pip install -r requirements.txt
```

## Uso

```bash
streamlit run app.py        # versión web
python prismastock.py       # versión por consola
python -m unittest          # pruebas
```

## Base de datos SQLite

La versión web guarda el catálogo de **Mi inventario** en `prismastock.db`,
un archivo SQLite que se crea automáticamente junto a `app.py`. No necesitas
instalar ni configurar un servidor de base de datos.

1. Abre la aplicación con `streamlit run app.py`.
2. En la barra lateral, selecciona **Mi inventario**.
3. Edita los productos y pulsa **Guardar catálogo en SQLite**.
4. La próxima vez que abras **Mi inventario**, el catálogo guardado se cargará
   automáticamente.

La tabla `productos` almacena el código, nombre, stock inicial, stock mínimo y
stock óptimo de cada producto. El código identifica de forma única cada fila.
Guardar reemplaza el catálogo almacenado por el que aparece en la tabla. Los
movimientos diarios (ventas y reposiciones) todavía no se guardan en la base
de datos.
