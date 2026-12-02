from contextlib import closing
import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).with_name("prismastock.db")


def initialize_database(database_path=DATABASE_PATH):
    with closing(sqlite3.connect(database_path)) as connection, connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS productos (
                codigo TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                stock_inicial INTEGER NOT NULL CHECK (stock_inicial >= 0),
                stock_minimo INTEGER NOT NULL CHECK (stock_minimo >= 0),
                stock_optimo INTEGER NOT NULL CHECK (stock_optimo > stock_minimo)
            )
            """
        )


def cargar_productos(database_path=DATABASE_PATH):
    initialize_database(database_path)
    with closing(sqlite3.connect(database_path)) as connection, connection:
        return connection.execute(
            """
            SELECT codigo, nombre, stock_inicial, stock_minimo, stock_optimo
            FROM productos
            ORDER BY codigo
            """
        ).fetchall()


def guardar_productos(productos, database_path=DATABASE_PATH):
    initialize_database(database_path)
    with closing(sqlite3.connect(database_path)) as connection, connection:
        connection.execute("DELETE FROM productos")
        connection.executemany(
            """
            INSERT INTO productos
                (codigo, nombre, stock_inicial, stock_minimo, stock_optimo)
            VALUES (?, ?, ?, ?, ?)
            """,
            productos,
        )
