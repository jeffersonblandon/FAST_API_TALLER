import sqlite3
from typing import List, Union
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
import database
import seguridad
import schemas

router = APIRouter(prefix="/usuarios", tags=["Usuarios y Autenticación"])


@router.post(
    "/registro",
    response_model=schemas.UsuarioResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un nuevo usuario",
    description="Crea un nuevo usuario (técnico o admin) con contraseña encriptada mediante bcrypt."
)
def registrar_usuario(datos: schemas.UsuarioRegistro):
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        password_hasheado = seguridad.hashear_password(datos.password)
        cursor.execute("""
            INSERT INTO usuarios (nombre, correo, password_hash, rol)
            VALUES (?, ?, ?, ?)
        """, (
            datos.nombre.strip(),
            datos.correo.lower().strip(),
            password_hasheado,
            datos.rol
        ))
        conexion.commit()
        nuevo_id = cursor.lastrowid
        return {
            "id": nuevo_id,
            "nombre": datos.nombre.strip(),
            "correo": datos.correo.lower().strip(),
            "rol": datos.rol
        }
    except sqlite3.IntegrityError:
        conexion.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo electrónico ya se encuentra registrado en el sistema"
        )
    finally:
        conexion.close()


@router.post(
    "/login",
    response_model=schemas.TokenResponse,
    summary="Iniciar sesión y obtener token JWT",
    description="Autentica las credenciales del usuario y emite un token JWT de acceso. Compatible con Swagger UI (OAuth2)."
)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    correo = form_data.username.lower().strip()
    usuario = seguridad.buscar_usuario_por_correo(correo)

    if usuario is None or not seguridad.verificar_password(form_data.password, usuario["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo electrónico o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = seguridad.crear_token_acceso(
        datos={"sub": usuario["correo"], "rol": usuario["rol"], "id": usuario["id"]}
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "usuario": {
            "id": usuario["id"],
            "nombre": usuario["nombre"],
            "correo": usuario["correo"],
            "rol": usuario["rol"]
        }
    }


@router.post(
    "/login/json",
    response_model=schemas.TokenResponse,
    summary="Iniciar sesión mediante JSON",
    description="Alternativa para clientes REST que prefieren enviar JSON en el body en lugar de form-data."
)
def login_json(datos: schemas.UsuarioLogin):
    correo = datos.correo.lower().strip()
    usuario = seguridad.buscar_usuario_por_correo(correo)

    if usuario is None or not seguridad.verificar_password(datos.password, usuario["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo electrónico o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = seguridad.crear_token_acceso(
        datos={"sub": usuario["correo"], "rol": usuario["rol"], "id": usuario["id"]}
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "usuario": {
            "id": usuario["id"],
            "nombre": usuario["nombre"],
            "correo": usuario["correo"],
            "rol": usuario["rol"]
        }
    }


@router.get(
    "/yo",
    response_model=schemas.UsuarioPerfil,
    summary="Consultar perfil del usuario autenticado",
    description="Retorna la información del usuario correspondiente al token JWT suministrado."
)
def obtener_perfil(usuario_actual: dict = Depends(seguridad.obtener_usuario_actual)):
    return {
        "id": usuario_actual["id"],
        "nombre": usuario_actual["nombre"],
        "correo": usuario_actual["correo"],
        "rol": usuario_actual["rol"]
    }


@router.get(
    "",
    response_model=List[schemas.UsuarioResponse],
    summary="Listar todos los usuarios del sistema",
    description="Operación administrativa exclusiva para consultar la lista de usuarios registrados."
)
def listar_usuarios(admin: dict = Depends(seguridad.requerir_admin)):
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT id, nombre, correo, rol FROM usuarios ORDER BY id ASC")
        filas = cursor.fetchall()
        return [dict(fila) for fila in filas]
    finally:
        conexion.close()

