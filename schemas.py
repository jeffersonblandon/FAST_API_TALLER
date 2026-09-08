import re
from typing import Optional, List, Literal
from pydantic import BaseModel, Field, field_validator


# Expresión regular para validar formato de correo electrónico sin dependencias externas
EMAIL_REGEX = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"


# ==========================================
# ESQUEMAS: USUARIOS Y AUTENTICACIÓN
# ==========================================

class UsuarioBase(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100, description="Nombre completo del usuario")
    correo: str = Field(..., description="Correo electrónico único del usuario")
    rol: Literal["admin", "tecnico"] = Field(default="tecnico", description="Rol del usuario (admin o tecnico)")

    @field_validator("correo")
    @classmethod
    def validar_correo(cls, valor: str) -> str:
        valor_limpio = valor.strip().lower()
        if not re.match(EMAIL_REGEX, valor_limpio):
            raise ValueError("El correo electrónico no tiene un formato válido (ejemplo: usuario@dominio.com)")
        return valor_limpio


class UsuarioRegistro(UsuarioBase):
    password: str = Field(..., min_length=6, description="Contraseña en texto plano (mínimo 6 caracteres)")


class UsuarioLogin(BaseModel):
    correo: str = Field(..., description="Correo registrado del usuario")
    password: str = Field(..., description="Contraseña del usuario")

    @field_validator("correo")
    @classmethod
    def validar_correo(cls, valor: str) -> str:
        valor_limpio = valor.strip().lower()
        if not re.match(EMAIL_REGEX, valor_limpio):
            raise ValueError("Formato de correo electrónico inválido")
        return valor_limpio


class UsuarioResponse(BaseModel):
    id: int
    nombre: str
    correo: str
    rol: str

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: UsuarioResponse


class UsuarioPerfil(UsuarioResponse):
    pass


# ==========================================
# ESQUEMAS: REPARACIONES
# ==========================================

ESTADOS_REPARACION = Literal[
    "Recibido",
    "En diagnóstico",
    "En reparación",
    "Listo para entregar",
    "Entregado"
]


class ReparacionBase(BaseModel):
    dispositivo: str = Field(..., min_length=2, max_length=50, description="Tipo de dispositivo (ej: Celular, Tablet)")
    marca: str = Field(..., min_length=2, max_length=50, description="Marca del dispositivo")
    modelo: str = Field(..., min_length=1, max_length=50, description="Modelo del dispositivo")
    problema_reportado: str = Field(..., min_length=3, description="Descripción del problema informado por el cliente")
    diagnostico: Optional[str] = Field(default=None, description="Concepto o diagnóstico técnico emitido")
    estado: ESTADOS_REPARACION = Field(default="Recibido", description="Estado actual de la reparación")
    costo: float = Field(..., ge=0.0, description="Costo total de la reparación (mayor o igual a cero)")
    fecha_ingreso: str = Field(..., description="Fecha y hora de ingreso del equipo (YYYY-MM-DD HH:MM:SS)")
    fecha_entrega: Optional[str] = Field(default=None, description="Fecha y hora de entrega al cliente")


class ReparacionCreate(ReparacionBase):
    cliente_id: int = Field(..., gt=0, description="ID del cliente al que pertenece la reparación")


class ReparacionUpdate(BaseModel):
    dispositivo: Optional[str] = Field(default=None, min_length=2, max_length=50)
    marca: Optional[str] = Field(default=None, min_length=2, max_length=50)
    modelo: Optional[str] = Field(default=None, min_length=1, max_length=50)
    problema_reportado: Optional[str] = Field(default=None, min_length=3)
    diagnostico: Optional[str] = None
    estado: Optional[ESTADOS_REPARACION] = None
    costo: Optional[float] = Field(default=None, ge=0.0)
    fecha_ingreso: Optional[str] = None
    fecha_entrega: Optional[str] = None


class ReparacionResponse(ReparacionBase):
    id: int
    cliente_id: int

    class Config:
        from_attributes = True


# ==========================================
# ESQUEMAS: CLIENTES
# ==========================================

class ClienteBase(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100, description="Nombre completo del cliente")
    telefono: str = Field(..., min_length=7, max_length=20, description="Teléfono de contacto")
    cedula: str = Field(..., min_length=5, max_length=20, description="Documento de identidad único")
    correo: Optional[str] = Field(default=None, description="Correo electrónico opcional")

    @field_validator("correo")
    @classmethod
    def validar_correo_opcional(cls, valor: Optional[str]) -> Optional[str]:
        if valor is not None and valor.strip():
            valor_limpio = valor.strip().lower()
            if not re.match(EMAIL_REGEX, valor_limpio):
                raise ValueError("El correo electrónico del cliente no tiene un formato válido")
            return valor_limpio
        return None


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(BaseModel):
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=100)
    telefono: Optional[str] = Field(default=None, min_length=7, max_length=20)
    cedula: Optional[str] = Field(default=None, min_length=5, max_length=20)
    correo: Optional[str] = None

    @field_validator("correo")
    @classmethod
    def validar_correo_opcional(cls, valor: Optional[str]) -> Optional[str]:
        if valor is not None and valor.strip():
            valor_limpio = valor.strip().lower()
            if not re.match(EMAIL_REGEX, valor_limpio):
                raise ValueError("El correo electrónico del cliente no tiene un formato válido")
            return valor_limpio
        return None


class ClienteResponse(ClienteBase):
    id: int

    class Config:
        from_attributes = True


class ClienteConReparacionesResponse(ClienteResponse):
    reparaciones: List[ReparacionResponse] = []

