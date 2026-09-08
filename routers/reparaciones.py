from typing import List
from fastapi import APIRouter, HTTPException, Depends, status
import database
import seguridad
import schemas

router = APIRouter(prefix="/reparaciones", tags=["Reparaciones"])


@router.get(
    "",
    response_model=List[schemas.ReparacionResponse],
    summary="Listar todas las reparaciones",
    description="Endpoint público para consultar la lista de todas las órdenes de servicio técnico registradas."
)
def listar_reparaciones():
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT * FROM reparaciones ORDER BY id ASC")
        filas = cursor.fetchall()
        return [dict(fila) for fila in filas]
    finally:
        conexion.close()


@router.get(
    "/{reparacion_id}",
    response_model=schemas.ReparacionResponse,
    summary="Obtener una reparación por su ID",
    description="Endpoint público para consultar el detalle de una orden de servicio mediante su ID."
)
def obtener_reparacion(reparacion_id: int):
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT * FROM reparaciones WHERE id = ?", (reparacion_id,))
        fila = cursor.fetchone()
        if fila is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Reparación con ID {reparacion_id} no encontrada"
            )
        return dict(fila)
    finally:
        conexion.close()


@router.post(
    "",
    response_model=schemas.ReparacionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar una nueva reparación",
    description="Endpoint protegido. Valida previamente que el cliente exista en la base de datos antes de registrar la orden."
)
def crear_reparacion(
    datos: schemas.ReparacionCreate,
    usuario: dict = Depends(seguridad.obtener_usuario_actual)
):
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        # Validación de Integridad Referencial: El cliente debe existir
        cursor.execute("SELECT id, nombre FROM clientes WHERE id = ?", (datos.cliente_id,))
        cliente = cursor.fetchone()
        if cliente is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El cliente con ID {datos.cliente_id} no existe en el sistema. Debe registrar el cliente previamente."
            )

        cursor.execute("""
            INSERT INTO reparaciones (
                cliente_id, dispositivo, marca, modelo, problema_reportado,
                diagnostico, estado, costo, fecha_ingreso, fecha_entrega
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datos.cliente_id,
            datos.dispositivo.strip(),
            datos.marca.strip(),
            datos.modelo.strip(),
            datos.problema_reportado.strip(),
            datos.diagnostico.strip() if datos.diagnostico else None,
            datos.estado,
            datos.costo,
            datos.fecha_ingreso.strip(),
            datos.fecha_entrega.strip() if datos.fecha_entrega else None
        ))
        conexion.commit()
        nuevo_id = cursor.lastrowid

        return {
            "id": nuevo_id,
            "cliente_id": datos.cliente_id,
            "dispositivo": datos.dispositivo.strip(),
            "marca": datos.marca.strip(),
            "modelo": datos.modelo.strip(),
            "problema_reportado": datos.problema_reportado.strip(),
            "diagnostico": datos.diagnostico.strip() if datos.diagnostico else None,
            "estado": datos.estado,
            "costo": datos.costo,
            "fecha_ingreso": datos.fecha_ingreso.strip(),
            "fecha_entrega": datos.fecha_entrega.strip() if datos.fecha_entrega else None
        }
    finally:
        conexion.close()


@router.put(
    "/{reparacion_id}",
    response_model=schemas.ReparacionResponse,
    summary="Actualizar una orden de reparación",
    description="Endpoint protegido para modificar diagnóstico, estado, costo o detalles técnicos de la reparación."
)
def actualizar_reparacion(
    reparacion_id: int,
    datos: schemas.ReparacionUpdate,
    usuario: dict = Depends(seguridad.obtener_usuario_actual)
):
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT * FROM reparaciones WHERE id = ?", (reparacion_id,))
        reparacion_existente = cursor.fetchone()
        if reparacion_existente is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Reparación con ID {reparacion_id} no encontrada"
            )

        nuevo_dispositivo = datos.dispositivo.strip() if datos.dispositivo is not None else reparacion_existente["dispositivo"]
        nueva_marca = datos.marca.strip() if datos.marca is not None else reparacion_existente["marca"]
        nuevo_modelo = datos.modelo.strip() if datos.modelo is not None else reparacion_existente["modelo"]
        nuevo_problema = datos.problema_reportado.strip() if datos.problema_reportado is not None else reparacion_existente["problema_reportado"]
        nuevo_diagnostico = datos.diagnostico.strip() if datos.diagnostico is not None else reparacion_existente["diagnostico"]
        nuevo_estado = datos.estado if datos.estado is not None else reparacion_existente["estado"]
        nuevo_costo = datos.costo if datos.costo is not None else reparacion_existente["costo"]
        nueva_fecha_ingreso = datos.fecha_ingreso.strip() if datos.fecha_ingreso is not None else reparacion_existente["fecha_ingreso"]
        nueva_fecha_entrega = datos.fecha_entrega.strip() if datos.fecha_entrega is not None else reparacion_existente["fecha_entrega"]

        cursor.execute("""
            UPDATE reparaciones
            SET dispositivo = ?, marca = ?, modelo = ?, problema_reportado = ?,
                diagnostico = ?, estado = ?, costo = ?, fecha_ingreso = ?, fecha_entrega = ?
            WHERE id = ?
        """, (
            nuevo_dispositivo,
            nueva_marca,
            nuevo_modelo,
            nuevo_problema,
            nuevo_diagnostico,
            nuevo_estado,
            nuevo_costo,
            nueva_fecha_ingreso,
            nueva_fecha_entrega,
            reparacion_id
        ))
        conexion.commit()

        return {
            "id": reparacion_id,
            "cliente_id": reparacion_existente["cliente_id"],
            "dispositivo": nuevo_dispositivo,
            "marca": nueva_marca,
            "modelo": nuevo_modelo,
            "problema_reportado": nuevo_problema,
            "diagnostico": nuevo_diagnostico,
            "estado": nuevo_estado,
            "costo": nuevo_costo,
            "fecha_ingreso": nueva_fecha_ingreso,
            "fecha_entrega": nueva_fecha_entrega
        }
    finally:
        conexion.close()


@router.delete(
    "/{reparacion_id}",
    summary="Eliminar una orden de reparación",
    description="Endpoint protegido para eliminar una orden de reparación por su ID."
)
def eliminar_reparacion(
    reparacion_id: int,
    usuario: dict = Depends(seguridad.obtener_usuario_actual)
):
    conexion = database.obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("SELECT * FROM reparaciones WHERE id = ?", (reparacion_id,))
        reparacion = cursor.fetchone()
        if reparacion is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Reparación con ID {reparacion_id} no encontrada"
            )

        cursor.execute("DELETE FROM reparaciones WHERE id = ?", (reparacion_id,))
        conexion.commit()

        return {
            "mensaje": "Reparación eliminada exitosamente",
            "id": reparacion_id,
            "eliminado_por": usuario["nombre"]
        }
    finally:
        conexion.close()

