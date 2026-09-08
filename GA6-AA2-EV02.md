# GA6-AA2-EV02 – Diseño del Modelo de Datos y Contrato de la API

**Programa de Formación:** Análisis y Desarrollo de Software (ADSO)  
**Código del Programa:** 228118  
**Fase del Proyecto:** Ejecución  
**Actividad de Aprendizaje:** GA6-AA2-EV02 – Diseño del modelo de datos y del contrato de la API  
**Aprendiz:** Jefferson Steven Blandón Gómez  
**Centro de Formación:** Centro de Tecnología de la Manufactura Avanzada (SENA CTMA)  

### Proyecto
**API REST para la gestión de clientes y reparaciones de un taller de reparación de celulares y dispositivos móviles.**

---

# 1. Diccionario de Datos

## 1.1 Tabla: `clientes`
Almacena la información de los propietarios de los dispositivos que ingresan al taller.

| Campo | Tipo SQLite | Restricciones | Descripción |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Identificador único del cliente |
| `nombre` | TEXT | NOT NULL | Nombre completo del cliente |
| `telefono` | TEXT | NOT NULL | Número de teléfono / contacto del cliente |
| `cedula` | TEXT | NOT NULL, UNIQUE | Documento de identidad único del cliente |
| `correo` | TEXT | NULL | Correo electrónico de contacto |

## 1.2 Tabla: `reparaciones`
Almacena las órdenes de servicio técnico y estado de cada dispositivo ingresado.

| Campo | Tipo SQLite | Restricciones | Descripción |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Identificador único de la reparación |
| `cliente_id` | INTEGER | NOT NULL, FOREIGN KEY (clientes.id) | Identificador del cliente propietario |
| `dispositivo` | TEXT | NOT NULL | Tipo de equipo (Ej: Celular, Tablet) |
| `marca` | TEXT | NOT NULL | Marca del dispositivo (Ej: Samsung, Apple, Xiaomi) |
| `modelo` | TEXT | NOT NULL | Modelo específico (Ej: Galaxy S21, iPhone 13) |
| `problema_reportado` | TEXT | NOT NULL | Falla o motivo de ingreso descrito por el cliente |
| `diagnostico` | TEXT | NULL | Concepto técnico emitido por el especialista |
| `estado` | TEXT | NOT NULL | Estado actual de la orden de servicio |
| `costo` | REAL | NOT NULL | Valor pactado o final del servicio técnico |
| `fecha_ingreso` | TEXT | NOT NULL | Fecha y hora de recepción (formato ISO/texto) |
| `fecha_entrega` | TEXT | NULL | Fecha de entrega al cliente (si aplica) |

## 1.3 Tabla: `usuarios`
Almacena los usuarios del sistema para control de acceso, roles y seguridad.

| Campo | Tipo SQLite | Restricciones | Descripción |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Identificador único del usuario |
| `nombre` | TEXT | NOT NULL | Nombre completo del técnico o administrador |
| `correo` | TEXT | NOT NULL, UNIQUE | Correo electrónico utilizado como login |
| `password_hash` | TEXT | NOT NULL | Contraseña encriptada mediante algoritmo bcrypt |
| `rol` | TEXT | NOT NULL | Rol en el sistema (`admin` o `tecnico`) |

---

# 2. Modelo Entidad-Relación (MER)

La relación cardinal entre `clientes` y `reparaciones` es de **uno a muchos (1:N)**: un cliente puede tener múltiples reparaciones registradas a lo largo del tiempo, pero cada orden de reparación pertenece a un único cliente existente.

```mermaid
erDiagram
    CLIENTES ||--o{ REPARACIONES : "tiene registradas"

    CLIENTES {
        INTEGER id PK
        TEXT nombre
        TEXT telefono
        TEXT cedula UK
        TEXT correo
    }

    REPARACIONES {
        INTEGER id PK
        INTEGER cliente_id FK
        TEXT dispositivo
        TEXT marca
        TEXT modelo
        TEXT problema_reportado
        TEXT diagnostico
        TEXT estado
        REAL costo
        TEXT fecha_ingreso
        TEXT fecha_entrega
    }

    USUARIOS {
        INTEGER id PK
        TEXT nombre
        TEXT correo UK
        TEXT password_hash
        TEXT rol
    }
```

---

# 3. Contrato de la API

## 3.1 Endpoints de Clientes (`/clientes`)

| Método HTTP | Ruta | Descripción | Permiso | Cuerpo de la Petición | Códigos de Respuesta |
|---|---|---|---|---|---|
| **GET** | `/clientes` | Listar todos los clientes registrados | Público | Ninguno | `200` (Éxito) |
| **GET** | `/clientes/{id}` | Obtener el detalle de un cliente por ID | Público | Ninguno | `200` (Éxito), `404` (No encontrado) |
| **POST** | `/clientes` | Registrar un nuevo cliente | Autenticado | `nombre`, `telefono`, `cedula`, `correo` | `201` (Creado), `400` (Cédula duplicada), `401` (No autenticado), `422` (Error validación) |
| **PUT** | `/clientes/{id}` | Actualizar información de un cliente | Autenticado | `nombre`, `telefono`, `cedula`, `correo` | `200` (Éxito), `400` (Cédula duplicada), `401` (No autenticado), `404` (No encontrado), `422` (Error validación) |
| **DELETE** | `/clientes/{id}` | Eliminar un cliente del sistema | **Solo Administrador** | Ninguno | `200` (Éxito), `400` (Tiene reparaciones asociadas), `401` (No autenticado), `403` (No autorizado - Requiere rol admin), `404` (No encontrado) |
| **GET** | `/clientes/{id}/reparaciones` | Obtener cliente con la lista anidada de sus reparaciones (Consulta JOIN) | Público | Ninguno | `200` (Éxito con arreglo anidado), `404` (Cliente no encontrado) |

## 3.2 Endpoints de Reparaciones (`/reparaciones`)

| Método HTTP | Ruta | Descripción | Permiso | Cuerpo de la Petición | Códigos de Respuesta |
|---|---|---|---|---|---|
| **GET** | `/reparaciones` | Listar todas las reparaciones | Público | Ninguno | `200` (Éxito) |
| **GET** | `/reparaciones/{id}` | Obtener una orden de reparación por ID | Público | Ninguno | `200` (Éxito), `404` (No encontrado) |
| **POST** | `/reparaciones` | Crear una nueva orden de servicio técnico | Autenticado | `cliente_id`, `dispositivo`, `marca`, `modelo`, `problema_reportado`, `diagnostico`, `estado`, `costo`, `fecha_ingreso`, `fecha_entrega` | `201` (Creado), `400` (Cliente no existe / Estado no válido), `401` (No autenticado), `422` (Error validación) |
| **PUT** | `/reparaciones/{id}` | Actualizar diagnóstico, estado, costo o datos de reparación | Autenticado | `dispositivo`, `marca`, `modelo`, `problema_reportado`, `diagnostico`, `estado`, `costo`, `fecha_entrega` | `200` (Éxito), `400` (Estado no válido), `401` (No autenticado), `404` (No encontrado), `422` (Error validación) |
| **DELETE** | `/reparaciones/{id}` | Eliminar una orden de reparación | Autenticado | Ninguno | `200` (Éxito), `401` (No autenticado), `404` (No encontrado) |

## 3.3 Endpoints de Autenticación y Usuarios (`/usuarios`)

| Método HTTP | Ruta | Descripción | Permiso | Cuerpo de la Petición | Códigos de Respuesta |
|---|---|---|---|---|---|
| **POST** | `/usuarios/registro` | Registrar un nuevo técnico o usuario | Público | `nombre`, `correo`, `password`, `rol` | `201` (Creado), `400` (Correo ya registrado), `422` (Error validación) |
| **POST** | `/usuarios/login` | Iniciar sesión y obtener token de acceso JWT | Público | `correo` (o `username`), `password` | `200` (Token generado), `400` / `401` (Credenciales inválidas), `422` (Error validación) |
| **GET** | `/usuarios/yo` | Consultar perfil del usuario autenticado | Autenticado | Ninguno | `200` (Perfil del usuario), `401` (Token ausente o inválido) |
| **GET** | `/usuarios` | Listar todos los usuarios del sistema | **Solo Administrador** | Ninguno | `200` (Listado de usuarios), `401` (No autenticado), `403` (Requiere rol admin) |

---

# 4. Reglas de Integridad y Lógica de Negocio

1. **Integridad Referencial de Entrada:** No se puede crear una reparación asociada a un `cliente_id` inexistente en la tabla `clientes`. La API verifica la existencia previa del cliente y retorna `400 Bad Request`.
2. **Integridad Referencial de Salida:** No se puede eliminar un cliente que tenga una o más reparaciones asociadas. Si se intenta, la API intercepta la restricción y retorna `400 Bad Request` indicando que existen registros dependientes.
3. **Unicidad de Documento de Identidad:** La cédula del cliente debe ser única en el sistema. Intentar registrar o actualizar con una cédula existente retorna `400 Bad Request`.
4. **Unicidad de Correo de Usuario:** El correo electrónico del usuario es su identificador de inicio de sesión y debe ser único.
5. **Costo No Negativo:** El costo de cualquier reparación debe ser un número real mayor o igual a cero (`costo >= 0.0`).
6. **Estados Controlados:** El campo `estado` de una reparación solo acepta los siguientes valores de dominio:
   - `Recibido`
   - `En diagnóstico`
   - `En reparación`
   - `Listo para entregar`
   - `Entregado`
7. **Criptografía Segura de Contraseñas:** Las contraseñas se almacenan únicamente como hashes criptográficos generados mediante `bcrypt` con sal. Jamás se guardan ni devuelven en texto plano.
8. **Control de Acceso Basado en Roles (RBAC):** Las operaciones de consulta son públicas; las operaciones de registro y edición requieren token JWT válido; las operaciones críticas (como eliminar clientes o ver todos los usuarios) están reservadas al rol `admin`.

---

# 5. Modelos Pydantic

## 5.1 Esquemas de Cliente

```python
class ClienteBase(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    telefono: str = Field(..., min_length=7, max_length=20)
    cedula: str = Field(..., min_length=5, max_length=20)
    correo: Optional[EmailStr] = None

class ClienteCreate(ClienteBase):
    pass

class ClienteUpdate(ClienteBase):
    pass

class ClienteResponse(ClienteBase):
    id: int

class ClienteConReparacionesResponse(ClienteResponse):
    reparaciones: List[ReparacionResponse] = []
```

## 5.2 Esquemas de Reparación

```python
class ReparacionBase(BaseModel):
    dispositivo: str = Field(..., min_length=2, max_length=50)
    marca: str = Field(..., min_length=2, max_length=50)
    modelo: str = Field(..., min_length=1, max_length=50)
    problema_reportado: str = Field(..., min_length=3)
    diagnostico: Optional[str] = None
    estado: Literal["Recibido", "En diagnóstico", "En reparación", "Listo para entregar", "Entregado"] = "Recibido"
    costo: float = Field(..., ge=0.0)
    fecha_ingreso: str = Field(...)
    fecha_entrega: Optional[str] = None

class ReparacionCreate(ReparacionBase):
    cliente_id: int = Field(..., gt=0)

class ReparacionUpdate(BaseModel):
    dispositivo: Optional[str] = None
    marca: Optional[str] = None
    modelo: Optional[str] = None
    problema_reportado: Optional[str] = None
    diagnostico: Optional[str] = None
    estado: Optional[Literal["Recibido", "En diagnóstico", "En reparación", "Listo para entregar", "Entregado"]] = None
    costo: Optional[float] = Field(None, ge=0.0)
    fecha_entrega: Optional[str] = None

class ReparacionResponse(ReparacionBase):
    id: int
    cliente_id: int
```

## 5.3 Esquemas de Usuario y Autenticación

```python
class UsuarioRegistro(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=100)
    correo: EmailStr
    password: str = Field(..., min_length=6)
    rol: Literal["admin", "tecnico"] = "tecnico"

class UsuarioLogin(BaseModel):
    correo: EmailStr
    password: str

class UsuarioResponse(BaseModel):
    id: int
    nombre: str
    correo: EmailStr
    rol: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: UsuarioResponse
```