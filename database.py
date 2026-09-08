import sqlite3
import bcrypt

DATABASE = "taller.db"


def obtener_conexion():
    """
    Retorna una nueva conexión a la base de datos SQLite con:
    - check_same_thread=False para permitir uso seguro en FastAPI / hilos.
    - row_factory = sqlite3.Row para acceder a las columnas por nombre de campo.
    - foreign_keys = ON para activar la validación de integridad referencial.
    """
    conexion = sqlite3.connect(
        DATABASE,
        check_same_thread=False
    )
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_tablas():
    """
    Crea las tablas necesarias para el sistema si no existen previamente:
    - usuarios: credenciales, hash de contraseña y roles.
    - clientes: entidad principal.
    - reparaciones: entidad dependiente con llave foránea hacia clientes.
    """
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


def _hashear(password: str) -> str:
    """Helper interno para generar hash seguro con bcrypt al sembrar datos."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def sembrar_datos():
    """
    Inserta datos iniciales de prueba (usuarios con contraseñas encriptadas,
    clientes de ejemplo y reparaciones asociadas) únicamente si las tablas están vacías.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    # 1. Sembrado de Usuarios
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    cantidad_usuarios = cursor.fetchone()[0]

    if cantidad_usuarios == 0:
        cursor.execute("""
            INSERT INTO usuarios (nombre, correo, password_hash, rol)
            VALUES (?, ?, ?, ?)
        """, (
            "Administrador del Taller",
            "admin@taller.com",
            _hashear("admin123"),
            "admin"
        ))

        cursor.execute("""
            INSERT INTO usuarios (nombre, correo, password_hash, rol)
            VALUES (?, ?, ?, ?)
        """, (
            "Carlos Técnico",
            "tecnico@taller.com",
            _hashear("tecnico123"),
            "tecnico"
        ))

    # 2. Sembrado de Clientes
    cursor.execute("SELECT COUNT(*) FROM clientes")
    cantidad_clientes = cursor.fetchone()[0]

    if cantidad_clientes == 0:
        cursor.execute("""
            INSERT INTO clientes (nombre, telefono, cedula, correo)
            VALUES (?, ?, ?, ?)
        """, (
            "Juan Pérez",
            "3001234567",
            "1000000001",
            "juan.perez@example.com"
        ))
        id_juan = cursor.lastrowid

        cursor.execute("""
            INSERT INTO clientes (nombre, telefono, cedula, correo)
            VALUES (?, ?, ?, ?)
        """, (
            "María Gómez",
            "3109876543",
            "1000000002",
            "maria.gomez@example.com"
        ))
        id_maria = cursor.lastrowid

        # 3. Sembrado de Reparaciones para los clientes creados
        cursor.execute("""
            INSERT INTO reparaciones 
            (cliente_id, dispositivo, marca, modelo, problema_reportado, diagnostico, estado, costo, fecha_ingreso, fecha_entrega)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            id_juan,
            "Celular",
            "Samsung",
            "Galaxy S21",
            "Pantalla rota tras caída",
            "Se requiere cambio de módulo display completo",
            "En reparación",
            250000.0,
            "2026-08-25 09:30:00",
            None
        ))

        cursor.execute("""
            INSERT INTO reparaciones 
            (cliente_id, dispositivo, marca, modelo, problema_reportado, diagnostico, estado, costo, fecha_ingreso, fecha_entrega)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            id_juan,
            "Tablet",
            "Apple",
            "iPad Air 4",
            "No carga la batería",
            "Pin de carga sulfatado, limpieza y reemplazo de puerto",
            "Listo para entregar",
            120000.0,
            "2026-08-24 14:15:00",
            None
        ))

        cursor.execute("""
            INSERT INTO reparaciones 
            (cliente_id, dispositivo, marca, modelo, problema_reportado, diagnostico, estado, costo, fecha_ingreso, fecha_entrega)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            id_maria,
            "Celular",
            "Xiaomi",
            "Redmi Note 11",
            "Se reinicia constantemente",
            "Falla en memoria NAND / software corrupto. Flasheo exitoso",
            "Entregado",
            80000.0,
            "2026-08-20 11:00:00",
            "2026-08-22 16:30:00"
        ))

    conexion.commit()
    conexion.close()