"""Exporta el resumen del período a un archivo Excel con formato."""

from copy import copy
from datetime import date
from io import BytesIO

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

VERDE_OSCURO = "1F5C45"
VERDE_CLARO = "E8F3EE"
GRIS_BORDE = "D0D7D3"
GRIS_TEXTO = "5F6B66"

# Letra grande y filas altas, para leer cómodamente.
LETRA = 14
LETRA_TITULO = 22
ALTO_FILA = 28
ALTO_ENCABEZADO = 50

ENTERO = "#,##0"
DOS_DECIMALES = "0.00"
UN_DECIMAL = "0.0"

ESTADOS = {
    "ALERTA CRÍTICA": ("FDE2E1", "9B1C1C"),
    "ALERTA PREVENTIVA": ("FFF1CC", "8A5A00"),
    "Normal": ("E3F4EA", "1E6B45"),
}

# Columna del resumen: (ancho, formato numérico o None para texto).
COLUMNAS = {
    "Código": (14, None),
    "Producto": (30, None),
    "Inicial": (14, ENTERO),
    "Ventas": (14, ENTERO),
    "Reposiciones": (20, ENTERO),
    "Stock actual": (18, ENTERO),
    "Mínimo": (14, ENTERO),
    "Consumo/día": (19, DOS_DECIMALES),
    "Días al mínimo": (20, UN_DECIMAL),
    "Días al agotamiento": (22, UN_DECIMAL),
    "Estado": (27, None),
    "Comprar": (15, ENTERO),
}
TOTALES = ("Inicial", "Ventas", "Reposiciones", "Stock actual", "Comprar")

BORDE = Border(bottom=Side(style="thin", color=GRIS_BORDE))
ENCABEZADO_FILL = PatternFill("solid", fgColor=VERDE_OSCURO)
ENCABEZADO_FONT = Font(bold=True, color="FFFFFF", size=LETRA)


def _titulo(hoja, texto, subtitulo, ancho):
    hoja["A1"] = texto
    hoja["A1"].font = Font(size=LETRA_TITULO, bold=True, color=VERDE_OSCURO)
    hoja["A2"] = subtitulo
    hoja["A2"].font = Font(italic=True, color=GRIS_TEXTO, size=LETRA - 1)
    hoja.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ancho)
    hoja.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ancho)
    hoja.row_dimensions[1].height = 36
    hoja.row_dimensions[2].height = 22


def _encabezados(hoja, fila, nombres):
    for col, nombre in enumerate(nombres, start=1):
        celda = hoja.cell(row=fila, column=col, value=nombre)
        celda.fill = ENCABEZADO_FILL
        celda.font = ENCABEZADO_FONT
        celda.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    hoja.row_dimensions[fila].height = ALTO_ENCABEZADO


def _agrandar_filas(hoja, desde_fila):
    """Letra grande, filas altas y texto centrado en vertical desde esa fila."""
    for fila in hoja.iter_rows(min_row=desde_fila):
        for celda in fila:
            fuente = copy(celda.font)
            fuente.size = LETRA
            celda.font = fuente
            alineacion = copy(celda.alignment)
            alineacion.vertical = "center"
            celda.alignment = alineacion
        hoja.row_dimensions[fila[0].row].height = ALTO_FILA


def _celda_dato(celda, nombre, valor, banda):
    """Escribe un dato del resumen con su formato; sin dato, muestra un guion."""
    sin_dato = pd.isna(valor)
    celda.value = "—" if sin_dato else valor
    celda.border = BORDE
    if banda:
        celda.fill = banda
    formato = COLUMNAS[nombre][1]
    if sin_dato:
        celda.alignment = Alignment(horizontal="center")
    elif formato:
        celda.number_format = formato
        celda.alignment = Alignment(horizontal="right")
    if nombre == "Estado" and valor in ESTADOS:
        fondo, texto = ESTADOS[valor]
        celda.fill = PatternFill("solid", fgColor=fondo)
        celda.font = Font(bold=True, color=texto)
        celda.alignment = Alignment(horizontal="center")


def _fila_totales(hoja, columnas, primera, ultima):
    """Fila de totales con fórmulas, para que siga cuadrando si se edita."""
    fila_total = ultima + 1
    hoja.cell(row=fila_total, column=1, value="Total")
    for col, nombre in enumerate(columnas, start=1):
        celda = hoja.cell(row=fila_total, column=col)
        if nombre in TOTALES:
            letra = get_column_letter(col)
            celda.value = f"=SUM({letra}{primera}:{letra}{ultima})"
            celda.number_format = ENTERO
            celda.alignment = Alignment(horizontal="right")
        celda.font = Font(bold=True, color=VERDE_OSCURO)
        celda.border = Border(top=Side(style="medium", color=VERDE_OSCURO))


def _hoja_resumen(hoja, resumen, dias):
    columnas = [c for c in COLUMNAS if c in resumen.columns]
    ancho = len(columnas)
    alertas = int((resumen["Estado"] != "Normal").sum())
    _titulo(
        hoja,
        "PrismaStock · Resumen del período",
        f"Generado el {date.today():%d-%m-%Y} · período de {dias} días · "
        f"{len(resumen)} productos · {alertas} con alerta",
        ancho,
    )

    fila_enc = 4
    _encabezados(hoja, fila_enc, columnas)

    for i, (_, registro) in enumerate(resumen.iterrows()):
        banda = PatternFill("solid", fgColor=VERDE_CLARO) if i % 2 else None
        for col, nombre in enumerate(columnas, start=1):
            _celda_dato(hoja.cell(row=fila_enc + 1 + i, column=col), nombre, registro[nombre], banda)

    ultima = fila_enc + len(resumen)
    _fila_totales(hoja, columnas, fila_enc + 1, ultima)
    _agrandar_filas(hoja, fila_enc + 1)
    for col, nombre in enumerate(columnas, start=1):
        hoja.column_dimensions[get_column_letter(col)].width = COLUMNAS[nombre][0]
    hoja.freeze_panes = hoja.cell(row=fila_enc + 1, column=3)
    hoja.auto_filter.ref = f"A{fila_enc}:{get_column_letter(ancho)}{ultima}"
    hoja.sheet_view.showGridLines = False
    hoja.page_setup.orientation = "landscape"
    hoja.page_setup.fitToWidth = 1
    hoja.page_setup.fitToHeight = 0
    hoja.sheet_properties.pageSetUpPr.fitToPage = True


def _hoja_proyeccion(hoja, proyeccion):
    productos = list(proyeccion.columns)
    _titulo(
        hoja,
        "Proyección del stock · I(t) = Mf − c·t",
        "Unidades estimadas por día si el consumo sigue igual al promedio del período.",
        len(productos) + 1,
    )
    fila_enc = 4
    _encabezados(hoja, fila_enc, ["Día", *productos])
    for i, (dia, valores) in enumerate(proyeccion.iterrows()):
        fila = fila_enc + 1 + i
        banda = PatternFill("solid", fgColor=VERDE_CLARO) if i % 2 else None
        hoja.cell(row=fila, column=1, value=dia).border = BORDE
        for col, producto in enumerate(productos, start=2):
            celda = hoja.cell(row=fila, column=col, value=float(valores[producto]))
            celda.number_format = UN_DECIMAL
            celda.border = BORDE
        if banda:
            for col in range(1, len(productos) + 2):
                hoja.cell(row=fila, column=col).fill = banda

    _agrandar_filas(hoja, fila_enc + 1)
    hoja.column_dimensions["A"].width = 13
    for col in range(2, len(productos) + 2):
        hoja.column_dimensions[get_column_letter(col)].width = 21
    hoja.freeze_panes = hoja.cell(row=fila_enc + 1, column=2)
    hoja.sheet_view.showGridLines = False

    ultima = fila_enc + len(proyeccion)
    grafico = LineChart()
    grafico.title = "Stock proyectado"
    grafico.y_axis.title = "Unidades"
    grafico.x_axis.title = "Día"
    grafico.height = 12
    grafico.width = 24
    datos = Reference(hoja, min_col=2, max_col=len(productos) + 1, min_row=fila_enc, max_row=ultima)
    grafico.add_data(datos, titles_from_data=True)
    grafico.set_categories(Reference(hoja, min_col=1, min_row=fila_enc + 1, max_row=ultima))
    hoja.add_chart(grafico, f"{get_column_letter(len(productos) + 3)}{fila_enc}")


def resumen_excel(resumen, proyeccion, dias):
    """Devuelve los bytes de un .xlsx con las hojas Resumen y Proyección."""
    libro = Workbook()
    _hoja_resumen(libro.active, resumen, dias)
    libro.active.title = "Resumen"
    _hoja_proyeccion(libro.create_sheet("Proyección"), proyeccion)
    salida = BytesIO()
    libro.save(salida)
    return salida.getvalue()
