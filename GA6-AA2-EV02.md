# GA6-AA2-EV02
## Diseño del modelo de datos y contrato de la API

### Proyecto

**API REST para la gestión de clientes y reparaciones de un taller de reparación de celulares.**

---

# 1. Diccionario de datos

## 1.1 Tabla: clientes

| Campo | Tipo SQLite | Restricciones | Descripción |
|---|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Identificador único del cliente |
| nombre | TEXT | NOT NULL | Nombre completo del cliente |
| telefono | TEXT | NOT NULL | Número de contacto del cliente |
| cedula | TEXT | NOT NULL, UNIQUE | Número de identificación del cliente |
| correo | TEXT | NULL | Correo electrónico del cliente |

## 1.2 Tabla: reparaciones

| Campo | Tipo SQLite | Restricciones | Descripción |
|---|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Identificador único de la reparación |
| cliente_id | INTEGER | NOT NULL, FOREIGN KEY | Identificador del cliente asociado a la reparación |
| dispositivo | TEXT | NOT NULL | Tipo de dispositivo recibido |
| marca | TEXT | NOT NULL | Marca del dispositivo |
| modelo | TEXT | NOT NULL | Modelo del dispositivo |
| problema_reportado | TEXT | NOT NULL | Problema indicado por el cliente |
| diagnostico | TEXT | NULL | Diagnóstico realizado por el técnico |
| estado | TEXT | NOT NULL | Estado actual de la reparación |
| costo | REAL | NOT NULL | Costo de la reparación |
| fecha_ingreso | TEXT | NOT NULL | Fecha de ingreso del dispositivo |
| fecha_entrega | TEXT | NULL | Fecha de entrega del dispositivo |

## 1.3 Tabla: usuarios

| Campo | Tipo SQLite | Restricciones | Descripción |
|---|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Identificador único del usuario |
| nombre | TEXT | NOT NULL | Nombre completo del usuario |
| correo | TEXT | NOT NULL, UNIQUE | Correo utilizado para iniciar sesión |
| password_hash | TEXT | NOT NULL | Contraseña almacenada mediante un hash seguro |
| rol | TEXT | NOT NULL | Rol que determina los permisos del usuario |

---

# 2. Modelo Entidad-Relación

La relación principal del sistema se establece entre las tablas `clientes` y `reparaciones`.

Un cliente puede tener una o varias reparaciones registradas, mientras que cada reparación pertenece a un único cliente.

```mermaid
erDiagram

    CLIENTES ||--o{ REPARACIONES : tiene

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
        USUARIOS {
        INTEGER id PK
        TEXT nombre
        TEXT correo UK
        TEXT password_hash
        TEXT rol
    }
   


# 3. Contrato de la API

El contrato de la API define los métodos HTTP, rutas, permisos, información enviada y posibles respuestas de cada endpoint.

## 3.1 Endpoints de clientes

| Método HTTP | Ruta | Descripción | Permiso | Cuerpo de la petición | Respuestas |
|---|---|---|---|---|---|
| GET | `/clientes` | Listar todos los clientes | Público | No requiere | 200 |
| GET | `/clientes/{id}` | Obtener un cliente por su ID | Público | No requiere | 200, 404 |
| POST | `/clientes` | Registrar un nuevo cliente | Autenticado | nombre, telefono, cedula, correo | 201, 400, 401 |
| PUT | `/clientes/{id}` | Actualizar un cliente | Autenticado | nombre, telefono, cedula, correo | 200, 400, 401, 404 |
| DELETE | `/clientes/{id}` | Eliminar un cliente | Administrador | No requiere | 200, 401, 403, 404 |

## 3.2 Endpoints de reparaciones

| Método HTTP | Ruta | Descripción | Permiso | Cuerpo de la petición | Respuestas |
|---|---|---|---|---|---|
| GET | `/reparaciones` | Listar todas las reparaciones | Público | No requiere | 200 |
| GET | `/reparaciones/{id}` | Obtener una reparación por su ID | Público | No requiere | 200, 404 |
| POST | `/reparaciones` | Registrar una nueva reparación | Autenticado | cliente_id, dispositivo, marca, modelo, problema_reportado, diagnostico, estado, costo, fecha_ingreso, fecha_entrega | 201, 400, 401 |
| PUT | `/reparaciones/{id}` | Actualizar una reparación | Autenticado | dispositivo, marca, modelo, problema_reportado, diagnostico, estado, costo, fecha_entrega | 200, 400, 401, 404 |
| DELETE | `/reparaciones/{id}` | Eliminar una reparación | Autenticado | No requiere | 200, 401, 404 |

## 3.3 Endpoint relacionado mediante JOIN

| Método HTTP | Ruta | Descripción | Permiso | Cuerpo de la petición | Respuestas |
|---|---|---|---|---|---|
| GET | `/clientes/{id}/reparaciones` | Obtener un cliente junto con todas sus reparaciones asociadas mediante una consulta JOIN | Público | No requiere | 200, 404 |

## 3.4 Endpoints de autenticación

| Método HTTP | Ruta | Descripción | Permiso | Cuerpo de la petición | Respuestas |
|---|---|---|---|---|---|
| POST | `/usuarios/registro` | Registrar un nuevo usuario | Público | nombre, correo, password, rol | 201, 400 |
| POST | `/usuarios/login` | Autenticar un usuario y generar un token JWT | Público | correo, password | 200, 400, 401 |


# 4. Reglas de integridad del sistema

El sistema deberá aplicar las siguientes reglas:

1. No se puede crear una reparación asociada a un cliente que no exista.

2. No se puede eliminar un cliente que tenga reparaciones asociadas.

3. La cédula de un cliente debe ser única y no puede repetirse.

4. El correo electrónico de un usuario debe ser único y no puede repetirse.

5. El costo de una reparación no puede ser negativo.

6. Una reparación debe estar asociada obligatoriamente a un cliente existente mediante la llave foránea `cliente_id`.

7. El estado de una reparación debe corresponder a uno de los estados permitidos por el sistema.

8. Las contraseñas de los usuarios no deben almacenarse en texto plano. Deben almacenarse mediante un hash seguro.

9. Las operaciones de modificación y eliminación deben requerir autenticación.

10. La eliminación de clientes estará restringida al rol administrador.


# 5. Modelos Pydantic

Los modelos Pydantic definirán la estructura y las validaciones de los datos que ingresan y salen de la API.

## 5.1 Cliente

### ClienteCreate

Modelo utilizado para registrar un nuevo cliente.

| Campo | Tipo | Obligatorio | Validación |
|---|---|---|---|
| `nombre` | str | Sí | No puede estar vacío |
| `telefono` | str | Sí | Debe contener información de contacto |
| `cedula` | str | Sí | Obligatoria y única |
| `correo` | str | No | Debe tener formato de correo válido si se proporciona |

### ClienteResponse

| Campo | Tipo | Obligatorio |
|---|---|---|
| `id` | int | Sí |
| `nombre` | str | Sí |
| `telefono` | str | Sí |
| `cedula` | str | Sí |
| `correo` | str | No |

## 5.2 Reparación

### ReparacionCreate

Modelo utilizado para registrar una nueva reparación.

| Campo | Tipo | Obligatorio | Validación |
|---|---|---|---|
| `cliente_id` | int | Sí | El cliente debe existir |
| `dispositivo` | str | Sí | No puede estar vacío |
| `marca` | str | Sí | No puede estar vacío |
| `modelo` | str | Sí | No puede estar vacío |
| `problema_reportado` | str | Sí | Debe describir el problema informado |
| `diagnostico` | str | No | Puede estar vacío inicialmente |
| `estado` | str | Sí | Debe corresponder a un estado permitido |
| `costo` | float | Sí | Debe ser mayor o igual a cero |
| `fecha_ingreso` | str | Sí | Fecha de recepción del dispositivo |
| `fecha_entrega` | str | No | Puede estar vacía mientras la reparación esté pendiente |

### ReparacionResponse

| Campo | Tipo | Obligatorio |
|---|---|---|
| `id` | int | Sí |
| `cliente_id` | int | Sí |
| `dispositivo` | str | Sí |
| `marca` | str | Sí |
| `modelo` | str | Sí |
| `problema_reportado` | str | Sí |
| `diagnostico` | str | No |
| `estado` | str | Sí |
| `costo` | float | Sí |
| `fecha_ingreso` | str | Sí |
| `fecha_entrega` | str | No |

### Estados permitidos para una reparación

- `Recibido`
- `En diagnóstico`
- `En reparación`
- `Listo para entregar`
- `Entregado`