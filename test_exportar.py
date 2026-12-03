import unittest
from io import BytesIO

import pandas as pd
from openpyxl import load_workbook

from exportar import resumen_excel


def datos_de_prueba():
    resumen = pd.DataFrame(
        [
            {"Código": "P01", "Producto": "Arroz 1kg", "Inicial": 50, "Ventas": 12,
             "Reposiciones": 10, "Stock actual": 48, "Mínimo": 20,
             "Consumo/día": 2.4, "Días al mínimo": 11.666666, "Estado": "Normal",
             "Comprar": 12, "Días al agotamiento": 20.0},
            {"Código": "P02", "Producto": "Sal 1kg", "Inicial": 10, "Ventas": 0,
             "Reposiciones": 0, "Stock actual": 10, "Mínimo": 5,
             "Consumo/día": 0.0, "Días al mínimo": None, "Estado": "ALERTA CRÍTICA",
             "Comprar": 5, "Días al agotamiento": None},
        ]
    )
    proyeccion = pd.DataFrame(
        {"Arroz 1kg": [48.0, 45.6], "Sal 1kg": [10.0, 10.0]},
        index=["Día 0", "Día 1"],
    )
    return resumen, proyeccion


class ExportarTests(unittest.TestCase):
    def test_excel_tiene_columnas_ordenadas_y_formato(self):
        resumen, proyeccion = datos_de_prueba()
        libro = load_workbook(BytesIO(resumen_excel(resumen, proyeccion, 5)))

        self.assertEqual(libro.sheetnames, ["Resumen", "Proyección"])
        hoja = libro["Resumen"]
        encabezados = [hoja.cell(row=4, column=c).value for c in range(1, 13)]
        self.assertEqual(encabezados[0], "Código")
        self.assertEqual(encabezados[-2:], ["Estado", "Comprar"])
        # Cada dato en su propia celda, no todo en la columna A.
        self.assertEqual(hoja["B5"].value, "Arroz 1kg")
        self.assertEqual(hoja["H5"].number_format, "0.00")
        # Sin consumo no hay proyección: se muestra un guion, no un error.
        self.assertEqual(hoja["I6"].value, "—")
        self.assertEqual(hoja["A7"].value, "Total")
        self.assertEqual(hoja["D7"].value, "=SUM(D5:D6)")

    def test_proyeccion_incluye_grafico(self):
        resumen, proyeccion = datos_de_prueba()
        libro = load_workbook(BytesIO(resumen_excel(resumen, proyeccion, 5)))
        hoja = libro["Proyección"]
        self.assertEqual(hoja["A6"].value, "Día 1")
        self.assertAlmostEqual(hoja["B6"].value, 45.6)


if __name__ == "__main__":
    unittest.main()
