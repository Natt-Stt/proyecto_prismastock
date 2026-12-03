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

## Qué hace

- Registra productos con stock inicial, mínimo y óptimo, y las ventas y reposiciones de cada día.
- Calcula el stock final, el consumo promedio y los días que faltan para llegar al mínimo y
  para agotarse.
- Clasifica cada producto:
  - **ALERTA CRÍTICA:** el stock está en el mínimo o bajo él.
  - **ALERTA PREVENTIVA:** llegará al mínimo en 2 días o menos.
  - **Normal:** en los demás casos.
- Indica cuántas unidades comprar para volver al stock óptimo.
- Proyecta el stock de los próximos días con la función afín I(t).
- Descarga el resumen en **Excel** con formato: hoja *Resumen*, con estados en color y una fila
  de totales, y hoja *Proyección*, con un gráfico.

## Instalación

En Windows se usa `py` (en otros sistemas, `python`):

```bash
py -m pip install -r requirements.txt
```

Si ya lo tenías instalado, vuelve a ejecutar este comando después de actualizar con `git pull`:
el resumen en Excel necesita `openpyxl`, y sin él la versión web no abre.

## Uso

```bash
py -m streamlit run app.py   # versión web (se abre en http://localhost:8501)
py prismastock.py            # versión por consola
py -m unittest               # pruebas
```

## Reglas de los datos

Las dos versiones validan lo mismo:

- **Códigos y nombres sin repetir.** Los nombres se comparan sin distinguir mayúsculas.
- **Stocks enteros y no negativos**, y el **stock óptimo mayor que el mínimo**.
- **El stock nunca queda negativo:** no se puede vender más de lo que hay en bodega.
  - La reposición de un día se suma antes de descontar las ventas de ese mismo día.
  - En la web, si las ventas superan el stock, se indica qué producto y qué día.
  - En la consola, no se acepta la cantidad y se vuelve a pedir.
- En la web, una celda de movimientos vacía cuenta como 0.
- Si se agregan o renombran productos, o se cambian los días del período, la web conserva los
  movimientos ya escritos. Se guardan por código de producto.

## Base de datos SQLite

La versión web guarda el catálogo de **Mi inventario** en `prismastock.db`,
un archivo SQLite que se crea automáticamente junto a `app.py`. No necesitas
instalar ni configurar un servidor de base de datos.

1. Abre la aplicación con `py -m streamlit run app.py`.
2. En la barra lateral, selecciona **Mi inventario**.
3. Edita los productos y pulsa **Guardar catálogo en SQLite**.
4. La próxima vez que abras **Mi inventario**, el catálogo guardado se cargará
   automáticamente.

La tabla `productos` almacena el código, nombre, stock inicial, stock mínimo y
stock óptimo de cada producto. El código identifica de forma única cada fila.
Guardar reemplaza el catálogo almacenado por el que aparece en la tabla.

**Pendiente:** los movimientos diarios (ventas y reposiciones) todavía no se guardan en la base
de datos. Se pierden al cerrar la aplicación, y el stock inicial guardado no se actualiza solo.

## Archivos

| Archivo | Contenido |
|---|---|
| `prismastock.py` | Funciones matemáticas y versión por consola |
| `app.py` | Versión web con Streamlit |
| `database.py` | Lectura y escritura del catálogo en SQLite |
| `exportar.py` | Resumen en Excel con formato |
| `test_prismastock.py`, `test_database.py`, `test_exportar.py`, `test_app.py` | Pruebas (`test_app.py` abre la web sin navegador) |
