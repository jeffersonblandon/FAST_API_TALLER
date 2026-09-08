import sqlite3
from typing import List
from fastapi import APIRouter, HTTPException, Depends, status
import database
import seguridad
import schemas

router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.get(
    "",
    response_model=List[schemas.ClienteResponse],
    summary="Listar todos los clientes",
    description="Endpoint público para consultar la lista de clientes registrados en el taller."
)
def listar_clientes():
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT * FROM clientes ORDER BY id ASC")
        filas = cursor.fetchall()
        return [dict(fila) for fila in filas]
    finally:
        conexion.close()


@router.get(
    "/{cliente_id}",
    response_model=schemas.ClienteResponse,
    summary="Obtener un cliente por su ID",
    description="Endpoint público para consultar los datos de un cliente específico mediante su identificador."
)
def obtener_cliente(cliente_id: int):
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,))
        fila = cursor.fetchone()
        if fila is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cliente con ID {cliente_id} no encontrado"
            )
        return dict(fila)
    finally:
        conexion.close()


@router.post(
    "",
    response_model=schemas.ClienteResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un nuevo cliente",
    description="Endpoint protegido que requiere autenticación. Valida que el documento de cédula sea único."
)
def crear_cliente(
    datos: schemas.ClienteCreate,
    usuario: dict = Depends(seguridad.obtener_usuario_actual)
):
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("""
            INSERT INTO clientes (nombre, telefono, cedula, correo)
            VALUES (?, ?, ?, ?)
        """, (
            datos.nombre.strip(),
            datos.telefono.strip(),
            datos.cedula.strip(),
            datos.correo.strip().lower() if datos.correo else None
        ))
        conexion.commit()
        nuevo_id = cursor.lastrowid
        return {
            "id": nuevo_id,
            "nombre": datos.nombre.strip(),
            "telefono": datos.telefono.strip(),
            "cedula": datos.cedula.strip(),
            "correo": datos.correo.strip().lower() if datos.correo else None
        }
    except sqlite3.IntegrityError:
        conexion.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe un cliente registrado con la cédula '{datos.cedula}'"
        )
    finally:
        conexion.close()


@router.put(
    "/{cliente_id}",
    response_model=schemas.ClienteResponse,
    summary="Actualizar los datos de un cliente",
    description="Endpoint protegido que permite modificar la información de contacto o documento de un cliente."
)
def actualizar_cliente(
    cliente_id: int,
    datos: schemas.ClienteUpdate,
    usuario: dict = Depends(seguridad.obtener_usuario_actual)
):
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,))
        cliente_existente = cursor.fetchone()
        if cliente_existente is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cliente con ID {cliente_id} no encontrado"
            )

        nuevo_nombre = datos.nombre.strip() if datos.nombre is not None else cliente_existente["nombre"]
        nuevo_telefono = datos.telefono.strip() if datos.telefono is not None else cliente_existente["telefono"]
        nueva_cedula = datos.cedula.strip() if datos.cedula is not None else cliente_existente["cedula"]
        nuevo_correo = datos.correo.strip().lower() if datos.correo is not None else cliente_existente["correo"]

        cursor.execute("""
            UPDATE clientes
            SET nombre = ?, telefono = ?, cedula = ?, correo = ?
            WHERE id = ?
        """, (
            nuevo_nombre,
            nuevo_telefono,
            nueva_cedula,
            nuevo_correo,
            cliente_id
        ))
        conexion.commit()

        return {
            "id": cliente_id,
            "nombre": nuevo_nombre,
            "telefono": nuevo_telefono,
            "cedula": nueva_cedula,
            "correo": nuevo_correo
        }
    except sqlite3.IntegrityError:
        conexion.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"La cédula '{datos.cedula}' ya pertenece a otro cliente registrado"
        )
    finally:
        conexion.close()


@router.delete(
    "/{cliente_id}",
    summary="Eliminar un cliente del sistema",
    description="Operación restringida exclusivamente al rol Administrador. Impide eliminar clientes que tengan reparaciones asociadas."
)
def eliminar_cliente(
    cliente_id: int,
    admin: dict = Depends(seguridad.requerir_admin)
):
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,))
        cliente = cursor.fetchone()
        if cliente is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cliente con ID {cliente_id} no encontrado"
            )

        # Regla de Integridad de Negocio: Verificar si el cliente tiene reparaciones
        cursor.execute("SELECT COUNT(*) FROM reparaciones WHERE cliente_id = ?", (cliente_id,))
        cantidad_reparaciones = cursor.fetchone()[0]

        if cantidad_reparaciones > 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No se puede eliminar el cliente porque tiene {cantidad_reparaciones} reparación(es) asociada(s). Elimine primero las reparaciones."
            )

        cursor.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
        conexion.commit()

        return {
            "mensaje": "Cliente eliminado exitosamente",
            "id": cliente_id,
            "eliminado_por": admin["nombre"]
        }
    finally:
        conexion.close()


@router.get(
    "/{cliente_id}/reparaciones",
    response_model=schemas.ClienteConReparacionesResponse,
    summary="Obtener cliente con sus reparaciones asociadas (Consulta JOIN)",
    description="Endpoint que combina las tablas 'clientes' y 'reparaciones' mediante un JOIN, devolviendo el cliente con el listado anidado de sus órdenes."
)
def obtener_cliente_con_reparaciones(cliente_id: int):
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        consulta_join = """
            SELECT 
                c.id AS cliente_id,
                c.nombre AS cliente_nombre,
                c.telefono AS cliente_telefono,
                c.cedula AS cliente_cedula,
                c.correo AS cliente_correo,
                r.id AS rep_id,
                r.dispositivo AS rep_dispositivo,
                r.marca AS rep_marca,
                r.modelo AS rep_modelo,
                r.problema_reportado AS rep_problema_reportado,
                r.diagnostico AS rep_diagnostico,
                r.estado AS rep_estado,
                r.costo AS rep_costo,
                r.fecha_ingreso AS rep_fecha_ingreso,
                r.fecha_entrega AS rep_fecha_entrega
            FROM clientes c
            LEFT JOIN reparaciones r ON c.id = r.cliente_id
            WHERE c.id = ?
            ORDER BY r.id ASC
        """
        cursor.execute(consulta_join, (cliente_id,))
        filas = cursor.fetchall()

        if not filas:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cliente con ID {cliente_id} no encontrado"
            )

        primera_fila = filas[0]
        cliente_data = {
            "id": primera_fila["cliente_id"],
            "nombre": primera_fila["cliente_nombre"],
            "telefono": primera_fila["cliente_telefono"],
            "cedula": primera_fila["cliente_cedula"],
            "correo": primera_fila["cliente_correo"],
            "reparaciones": []
        }

        for fila in filas:
            if fila["rep_id"] is not None:
                cliente_data["reparaciones"].append({
                    "id": fila["rep_id"],
                    "cliente_id": primera_fila["cliente_id"],
                    "dispositivo": fila["rep_dispositivo"],
                    "marca": fila["rep_marca"],
                    "modelo": fila["rep_modelo"],
                    "problema_reportado": fila["rep_problema_reportado"],
                    "diagnostico": fila["rep_diagnostico"],
                    "estado": fila["rep_estado"],
                    "costo": fila["rep_costo"],
                    "fecha_ingreso": fila["rep_fecha_ingreso"],
                    "fecha_entrega": fila["rep_fecha_entrega"]
                })

        return cliente_data
    finally:
        conexion.close()

