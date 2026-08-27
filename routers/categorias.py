from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
import seguridad

router = APIRouter(prefix="/categorias", tags=["Categorias"])

class CategoriaEntrada(BaseModel):
    nombre: str

# GET: Público
@router.get("")
def listar_categorias():
    return [{"id": 1, "nombre": "Electrónica"}]

# GET por ID: Público
@router.get("/{categoria_id}")
def obtener_categoria(categoria_id: int):
    return {"id": categoria_id, "nombre": "Electrónica"}

# POST: Requiere autenticación
@router.post("", status_code=201)
def crear_categoria(datos: CategoriaEntrada, usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    return {"mensaje": "Categoría creada", "categoria": datos.nombre, "creado_por": usuario["username"]}

# PUT: Requiere autenticación
@router.put("/{categoria_id}")
def actualizar_categoria(categoria_id: int, datos: CategoriaEntrada, usuario: dict = Depends(seguridad.obtener_usuario_actual)):
    return {"mensaje": f"Categoría {categoria_id} actualizada por {usuario['username']}"}

# DELETE: Requiere rol Admin
@router.delete("/{categoria_id}")
def eliminar_categoria(categoria_id: int, admin: dict = Depends(seguridad.requerir_admin)):
    return {"mensaje": f"Categoría {categoria_id} eliminada por el admin {admin['username']}"}