import sqlite3


DATABASE = "taller.db"


def obtener_conexion():
    conexion = sqlite3.connect(
        DATABASE,
        check_same_thread=False
    )
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_tablas():
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            correo TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            rol TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT NOT NULL,
            cedula TEXT NOT NULL UNIQUE,
            correo TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reparaciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            dispositivo TEXT NOT NULL,
            marca TEXT NOT NULL,
            modelo TEXT NOT NULL,
            problema_reportado TEXT NOT NULL,
            diagnostico TEXT,
            estado TEXT NOT NULL,
            costo REAL NOT NULL,
            fecha_ingreso TEXT NOT NULL,
            fecha_entrega TEXT,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        )
    """)

    conexion.commit()
    conexion.close()


def sembrar_datos():
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT COUNT(*) FROM usuarios")
    cantidad_usuarios = cursor.fetchone()[0]

    if cantidad_usuarios == 0:
        cursor.execute("""
            INSERT INTO usuarios
            (nombre, correo, password_hash, rol)
            VALUES (?, ?, ?, ?)
        """, (
            "Administrador",
            "admin@taller.com",
            "PENDIENTE",
            "admin"
        ))

    cursor.execute("SELECT COUNT(*) FROM clientes")
    cantidad_clientes = cursor.fetchone()[0]

    if cantidad_clientes == 0:
        cursor.execute("""
            INSERT INTO clientes
            (nombre, telefono, cedula, correo)
            VALUES (?, ?, ?, ?)
        """, (
            "Juan Pérez",
            "3001234567",
            "1000000001",
            "juan@example.com"
        ))

        cursor.execute("""
            INSERT INTO clientes
            (nombre, telefono, cedula, correo)
            VALUES (?, ?, ?, ?)
        """, (
            "María Gómez",
            "3109876543",
            "1000000002",
            "maria@example.com"
        ))

    conexion.commit()
    conexion.close()