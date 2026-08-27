from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
import seguridad

router = APIRouter(prefix="/productos", tags=["Productos"])

# Esquema de datos para Producto
class ProductoEntrada(BaseModel):
    nombre: str
    precio: float

# GET: Público (Sin protección)
@router.get("")
def listar_productos():
    return [{"id": 1, "nombre": "Teclado Mecánico", "precio": 45.0}]

# POST: Requiere autenticación
@router.post("", status_code=201)
def crear_producto(datos: ProductoEntrada, usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    nuevo = {"id": 2, "nombre": datos.nombre, "precio": datos.precio}
    return {"mensaje": "Producto creado", "producto": nuevo, "creado_por": usuario["username"]}

# PUT: Requiere autenticación (Ejercicio de apropiación #4)
@router.put("/{producto_id}")
def actualizar_producto(producto_id: int, datos: ProductoEntrada, usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    return {"mensaje": f"Producto {producto_id} actualizado", "actualizado_por": usuario["username"]}

# DELETE: Requiere rol Admin
@router.delete("/{producto_id}")
def eliminar_producto(producto_id: int, admin: dict = Depends(seguridad.requerir_admin)):
    return {"mensaje": f"Producto {producto_id} eliminado exitosamente por el admin {admin['username']}"}