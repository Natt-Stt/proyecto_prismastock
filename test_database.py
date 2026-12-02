import tempfile
import unittest
from pathlib import Path

from database import cargar_productos, guardar_productos, initialize_database


class DatabaseTests(unittest.TestCase):
    def test_saves_and_replaces_product_catalog(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "test.db"
            initialize_database(database_path)

            first_catalog = [
                ("P01", "Arroz 1kg", 50, 20, 60),
                ("P02", "Aceite 1L", 30, 25, 40),
            ]
            guardar_productos(first_catalog, database_path)
            self.assertEqual(cargar_productos(database_path), first_catalog)

            updated_catalog = [("P03", "Azúcar 1kg", 20, 15, 30)]
            guardar_productos(updated_catalog, database_path)
            self.assertEqual(cargar_productos(database_path), updated_catalog)


if __name__ == "__main__":
    unittest.main()
