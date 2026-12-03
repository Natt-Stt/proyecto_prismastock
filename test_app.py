"""Pruebas de la versión web: abren app.py sin navegador (AppTest de Streamlit)."""

import unittest
from unittest import mock

from streamlit.testing.v1 import AppTest

SALES_BASE = "sales_base_Demostración"


def abrir_demo():
    return AppTest.from_file("app.py", default_timeout=30).run()


class AppTests(unittest.TestCase):
    def test_demo_loads_without_errors(self):
        at = abrir_demo()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[0].value, "25")
        self.assertEqual(at.metric[2].value, "2")

    def test_empty_cell_counts_as_zero(self):
        at = abrir_demo()
        at.session_state[SALES_BASE].loc[0, "Día 1"] = None  # Arroz vendía 3
        at.run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[0].value, "22")

    def test_negative_stock_is_reported(self):
        at = abrir_demo()
        at.session_state[SALES_BASE].loc[2, "Día 1"] = 25  # Azúcar tiene 20
        at.run()
        self.assertFalse(at.exception)
        self.assertTrue(any("P03" in e.value for e in at.error))
        self.assertFalse(at.metric)

    def test_movements_survive_period_change(self):
        at = abrir_demo()
        at.sidebar.number_input[0].set_value(6).run()
        base = at.session_state[SALES_BASE]
        self.assertEqual(base.loc[0, "Día 1"], 3)
        self.assertEqual(base.loc[0, "Día 6"], 0)
        self.assertEqual(at.metric[0].value, "25")

    def test_duplicate_product_names_are_rejected(self):
        catalogo = [
            ("P01", "Arroz", 10, 2, 20),
            ("P02", "arroz", 10, 2, 20),
        ]
        with (
            mock.patch("database.initialize_database"),
            mock.patch("database.cargar_productos", return_value=catalogo),
        ):
            at = abrir_demo()
            at.sidebar.radio[0].set_value("Mi inventario").run()
        self.assertFalse(at.exception)
        self.assertTrue(any("sin repetir" in w.value for w in at.warning))
        self.assertFalse(at.metric)


if __name__ == "__main__":
    unittest.main()
