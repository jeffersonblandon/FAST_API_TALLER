# GA6-AA2-EV02
## Diseño del modelo de datos y contrato de la API

### Proyecto
API REST para la gestión de clientes y reparaciones de un taller de reparación de celulares.

## 1. Diccionario de datos

### Tabla: clientes

| Campo | Tipo SQLite | Restricciones | Descripción |
|---|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Identificador único del cliente |
| nombre | TEXT | NOT NULL | Nombre completo del cliente |
| telefono | TEXT | NOT NULL | Número de contacto del cliente |
| cedula | TEXT | NOT NULL, UNIQUE | Número de identificación del cliente |
| correo | TEXT | — | Correo electrónico del cliente |

### Tabla: reparaciones

| Campo | Tipo SQLite | Restricciones | Descripción |
|---|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Identificador único de la reparación |
| cliente_id | INTEGER | NOT NULL, FOREIGN KEY | Identificador del cliente asociado a la reparación |
| dispositivo | TEXT | NOT NULL | Tipo de dispositivo recibido |
| marca | TEXT | NOT NULL | Marca del dispositivo |
| modelo | TEXT | NOT NULL | Modelo del dispositivo |
| problema_reportado | TEXT | NOT NULL | Problema indicado por el cliente |
| diagnostico | TEXT | — | Diagnóstico realizado por el técnico |
| estado | TEXT | NOT NULL | Estado actual de la reparación |
| costo | REAL | NOT NULL | Costo de la reparación |
| fecha_ingreso | TEXT | NOT NULL | Fecha de ingreso del dispositivo |
| fecha_entrega | TEXT | — | Fecha de entrega del dispositivo |

### Tabla: usuarios

| Campo | Tipo SQLite | Restricciones | Descripción |
|---|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | Identificador único del usuario |
| nombre | TEXT | NOT NULL | Nombre completo del usuario |
| correo | TEXT | NOT NULL, UNIQUE | Correo utilizado para iniciar sesión |
| password_hash | TEXT | NOT NULL | Contraseña almacenada mediante un hash seguro |
| rol | TEXT | NOT NULL | Rol que determina los permisos del usuario |

## 2. Modelo Entidad-Relación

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

    
### ⚠️ Ojo

En tu archivo Markdown debe quedar así:

```text id="6k4x7h"
## 2. Modelo Entidad-Relación

```mermaid
erDiagram
...


Es decir, tienes **tres tildes invertidas** antes de `mermaid` y otras tres después del diagrama.

---

# ¿Qué estamos representando?

Esta línea:

```text id="2m1mkn"
CLIENTES ||--o{ REPARACIONES : tiene



## 3. Contrato de la API

### Endpoints de clientes

| Método HTTP | Ruta | Descripción | Permiso | Cuerpo de la petición | Respuestas |
|---|---|---|---|---|---|
| GET | `/clientes` | Listar todos los clientes | Público | No requiere | 200 |
| GET | `/clientes/{id}` | Obtener un cliente por su ID | Público | No requiere | 200, 404 |
| POST | `/clientes` | Registrar un nuevo cliente | Autenticado | nombre, telefono, cedula, correo | 201, 400, 401 |
| PUT | `/clientes/{id}` | Actualizar un cliente | Autenticado | nombre, telefono, cedula, correo | 200, 400, 401, 404 |
| DELETE | `/clientes/{id}` | Eliminar un cliente | Administrador | No requiere | 200, 401, 403, 404 |

### Endpoints de reparaciones

| Método HTTP | Ruta | Descripción | Permiso | Cuerpo de la petición | Respuestas |
|---|---|---|---|---|---|
| GET | `/reparaciones` | Listar todas las reparaciones | Público | No requiere | 200 |
| GET | `/reparaciones/{id}` | Obtener una reparación por su ID | Público | No requiere | 200, 404 |
| POST | `/reparaciones` | Registrar una nueva reparación | Autenticado | cliente_id, dispositivo, marca, modelo, problema_reportado, diagnostico, estado, costo, fecha_ingreso, fecha_entrega | 201, 400, 401 |
| PUT | `/reparaciones/{id}` | Actualizar una reparación | Autenticado | dispositivo, marca, modelo, problema_reportado, diagnostico, estado, costo, fecha_entrega | 200, 400, 401, 404 |
| DELETE | `/reparaciones/{id}` | Eliminar una reparación | Autenticado | No requiere | 200, 401, 404 |

### Endpoint relacionado

| Método HTTP | Ruta | Descripción | Permiso | Cuerpo de la petición | Respuestas |
|---|---|---|---|---|---|
| GET | `/clientes/{id}/reparaciones` | Obtener un cliente junto con todas sus reparaciones asociadas mediante JOIN | Público | No requiere | 200, 404 |