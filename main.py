from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import database
from routers import usuarios, clientes, reparaciones


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Evento de ciclo de vida (lifespan) de FastAPI:
    Al arrancar la aplicación, garantiza la creación de las tablas SQLite
    y la siembra de datos iniciales de prueba (usuarios con hash bcrypt, clientes y reparaciones).
    """
    database.crear_tablas()
    database.sembrar_datos()
    yield


app = FastAPI(
    title="🔧 API REST - Taller de Reparación de Celulares",
    description="""
## 📱 Sistema de Información y Gestión para Servicio Técnico

Esta API REST permite gestionar el flujo operativo completo de un taller de reparación de celulares y dispositivos móviles:

* **👥 Clientes:** Registro, consulta, actualización y eliminación controlada de clientes.
* **🛠️ Reparaciones:** Control de órdenes de servicio técnico, estados del equipo, diagnósticos y costos.
* **🔗 Consulta Relacionada (JOIN):** Consulta consolidada de un cliente con el historial anidado de todas sus reparaciones.
* **🔐 Seguridad y Autenticación:** Cifrado seguro de contraseñas con **bcrypt**, emisión de tokens **JWT** y control de acceso basado en roles (**RBAC** con roles `admin` y `tecnico`).

---
*Desarrollado para el Proyecto Integrador GA6 - Análisis y Desarrollo de Software (ADSO) - SENA CTMA.*
    """,
    version="1.0.0",
    summary="API REST para Taller de Reparaciones de Dispositivos Móviles",
    lifespan=lifespan
)

# Configuración de CORS para permitir consumo desde clientes web o herramientas externas
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Montaje modular de enrutadores
app.include_router(usuarios.router)
app.include_router(clientes.router)
app.include_router(reparaciones.router)


@app.get(
    "/",
    tags=["General"],
    summary="Estado de la API",
    description="Endpoint raíz para verificar el estado de operatividad de la API REST."
)
def raiz():
    return {
        "mensaje": "Bienvenido a la API REST del Taller de Reparación de Celulares",
        "estado": "Operativo",
        "version": "1.0.0",
        "documentacion_swagger": "/docs",
        "documentacion_redoc": "/redoc"
    }