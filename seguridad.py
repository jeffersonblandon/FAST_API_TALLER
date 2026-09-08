from datetime import datetime, timedelta, timezone
from typing import Optional
import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import database

# ==========================================
# CONFIGURACIÓN DE SEGURIDAD
# ==========================================
SECRET_KEY = "clave-super-secreta-del-taller-de-reparaciones-sena-adso"
ALGORITMO = "HS256"
MINUTOS_EXPIRACION = 60

oauth2_esquema = OAuth2PasswordBearer(tokenUrl="/usuarios/login")


# ==========================================
# FUNCIONES CRIPTOGRÁFICAS (BCRYPT)
# ==========================================

def hashear_password(password: str) -> str:
    """Genera un hash seguro con sal aleatoria usando bcrypt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verificar_password(password_plano: str, password_hasheado: str) -> bool:
    """Verifica si la contraseña en texto plano coincide con el hash almacenado."""
    return bcrypt.checkpw(password_plano.encode("utf-8"), password_hasheado.encode("utf-8"))


# ==========================================
# FUNCIONES DE TOKENS JWT
# ==========================================

def crear_token_acceso(datos: dict, expiracion_minutos: Optional[int] = None) -> str:
    """Crea un token JWT firmado con fecha de expiración."""
    datos_a_codificar = datos.copy()
    tiempo_expira = datetime.now(timezone.utc) + timedelta(
        minutes=expiracion_minutos if expiracion_minutos else MINUTOS_EXPIRACION
    )
    datos_a_codificar.update({"exp": tiempo_expira})
    return jwt.encode(datos_a_codificar, SECRET_KEY, algorithm=ALGORITMO)


# ==========================================
# CONSULTA DE USUARIOS EN BASE DE DATOS
# ==========================================

def buscar_usuario_por_correo(correo: str) -> Optional[dict]:
    """Busca un usuario en la tabla 'usuarios' de SQLite usando una consulta parametrizada."""
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT * FROM usuarios WHERE correo = ?", (correo,))
        fila = cursor.fetchone()
        if fila:
            return dict(fila)
        return None
    finally:
        conexion.close()


def buscar_usuario_por_id(usuario_id: int) -> Optional[dict]:
    """Busca un usuario por su ID en la base de datos."""
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
        fila = cursor.fetchone()
        if fila:
            return dict(fila)
        return None
    finally:
        conexion.close()


# ==========================================
# DEPENDENCIAS DE AUTENTICACIÓN Y ROLES
# ==========================================

def obtener_usuario_actual(token: str = Depends(oauth2_esquema)) -> dict:
    """
    Dependencia de FastAPI: valida el token Bearer JWT y recupera el usuario desde SQLite.
    Lanza HTTP 401 si el token es inválido, expiró o el usuario no existe en la BD.
    """
    excepcion_credenciales = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token de autenticación inválido o expirado",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITMO])
        correo: str = payload.get("sub")
        if correo is None:
            raise excepcion_credenciales
    except jwt.PyJWTError:
        raise excepcion_credenciales

    usuario = buscar_usuario_por_correo(correo)
    if usuario is None:
        raise excepcion_credenciales

    return usuario


def requerir_admin(usuario: dict = Depends(obtener_usuario_actual)) -> dict:
    """
    Dependencia de FastAPI: exige que el usuario autenticado tenga el rol 'admin'.
    Lanza HTTP 403 Forbidden si el rol es insuficiente.
    """
    if usuario.get("rol") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado: esta operación está reservada exclusivamente para administradores"
        )
    return usuario