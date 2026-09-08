# 🔧 API REST para Gestión de Taller de Reparación de Celulares

[![FastAPI](https://img.shields.io/badge/FastAPI-0.141.1-009688.svg?style=flat&logo=FastAPI&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57.svg?style=flat&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![JWT](https://img.shields.io/badge/JWT-PyJWT-black.svg?style=flat&logo=jsonwebtokens&logoColor=white)](https://jwt.io/)
[![Bcrypt](https://img.shields.io/badge/Security-Bcrypt-red.svg?style=flat)](https://pypi.org/project/bcrypt/)

Proyecto Integrador correspondiente a la **Guía de Aprendizaje GA6** del programa de formación **Análisis y Desarrollo de Software (ADSO)** del SENA CTMA.

---

## 📋 1. Descripción del Proyecto y Alcance

### 💡 Problema que Resuelve
En la mayoría de talleres de servicio técnico y reparación de dispositivos móviles de barrio, el registro de clientes, el estado de los equipos recibidos, los diagnósticos y los costos se gestionan de forma manual mediante libretas de papel o chats de WhatsApp. Esto provoca pérdida de trazabilidad, imposibilidad de consultar historiales de garantía, extravío de datos de contacto y falta de control administrativo.

### 🎯 Frase de Alcance
> **«Mi API permite a los técnicos y administradores gestionar clientes y reparaciones, de modo que puedan llevar el control de los ingresos de dispositivos, diagnósticos y entregas sin perder información en registros manuales.»**

---

## 🗄️ 2. Modelo Entidad-Relación (MER)

El sistema implementa dos entidades principales con relación **Uno a Muchos (1:N)** y una entidad de seguridad para la autenticación:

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

## 👥 3. Usuarios de Prueba y Credenciales del Sistema

Al iniciar la aplicación por primera vez, el evento `lifespan` siembra automáticamente los siguientes usuarios en la base de datos `taller.db` con contraseñas encriptadas con `bcrypt`:

| Rol | Nombre | Correo Electrónico (Login) | Contraseña | Permisos Clave |
|---|---|---|---|---|
| **Administrador** | Administrador del Taller | `admin@taller.com` | `admin123` | Control total del sistema, eliminación de clientes y listado de usuarios. |
| **Técnico** | Carlos Técnico | `tecnico@taller.com` | `tecnico123` | Registro y edición de clientes y órdenes de reparación. |

---

## 🚀 4. Requisitos Previos e Instalación

### Requisitos
- **Python:** Versión 3.10 o superior instalada.
- **Git:** Para clonar el repositorio.

### Paso a Paso para Ejecutar el Proyecto

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/TU-USUARIO/FAST_API_TALLER.git
   cd FAST_API_TALLER
   ```

2. **Crear y activar el entorno virtual:**
   - En Windows (PowerShell):
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - En Linux / macOS:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Iniciar el servidor de desarrollo:**
   ```bash
   uvicorn main:app --reload
   ```

5. **Acceder a la documentación interactiva:**
   - **Swagger UI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - **ReDoc:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 📡 5. Contrato de Endpoints de la API

### 🔐 5.1 Módulo de Usuarios y Autenticación (`/usuarios`)

| Método | Ruta | Permiso | Descripción | Códigos HTTP |
|---|---|---|---|---|
| `POST` | `/usuarios/registro` | Público | Registra un nuevo usuario encriptando su clave | `201`, `400`, `422` |
| `POST` | `/usuarios/login` | Público | Autenticación OAuth2 / Form-data que emite token JWT | `200`, `401`, `422` |
| `POST` | `/usuarios/login/json` | Público | Autenticación alternativa mediante cuerpo JSON | `200`, `401`, `422` |
| `GET` | `/usuarios/yo` | Autenticado | Obtiene los datos del usuario logueado actualmente | `200`, `401` |
| `GET` | `/usuarios` | **Admin** | Lista todos los usuarios registrados en el sistema | `200`, `401`, `403` |

### 👥 5.2 Módulo de Clientes (`/clientes`)

| Método | Ruta | Permiso | Descripción | Códigos HTTP |
|---|---|---|---|---|
| `GET` | `/clientes` | Público | Lista todos los clientes registrados | `200` |
| `GET` | `/clientes/{id}` | Público | Obtiene un cliente por su ID | `200`, `404` |
| `POST` | `/clientes` | Autenticado | Crea un nuevo cliente validando cédula única | `201`, `400`, `401`, `422` |
| `PUT` | `/clientes/{id}` | Autenticado | Actualiza los datos de un cliente existente | `200`, `400`, `401`, `404`, `422` |
| `DELETE` | `/clientes/{id}` | **Admin** | Elimina un cliente si no tiene reparaciones activas | `200`, `400`, `401`, `403`, `404` |
| `GET` | `/clientes/{id}/reparaciones` | Público | **Consulta JOIN:** Cliente con sus reparaciones anidadas | `200`, `404` |

### 🛠️ 5.3 Módulo de Reparaciones (`/reparaciones`)

| Método | Ruta | Permiso | Descripción | Códigos HTTP |
|---|---|---|---|---|
| `GET` | `/reparaciones` | Público | Lista todas las órdenes de servicio técnico | `200` |
| `GET` | `/reparaciones/{id}` | Público | Obtiene una orden de reparación por ID | `200`, `404` |
| `POST` | `/reparaciones` | Autenticado | Registra una reparación (valida que `cliente_id` exista) | `201`, `400`, `401`, `422` |
| `PUT` | `/reparaciones/{id}` | Autenticado | Actualiza diagnóstico, estado, costo o datos del equipo | `200`, `400`, `401`, `404`, `422` |
| `DELETE` | `/reparaciones/{id}` | Autenticado | Elimina una orden de reparación por su ID | `200`, `401`, `404` |

---

## 🛡️ 6. Reglas de Integridad y Seguridad Implementadas

1. **Persistencia e Integridad Referencial:** Todas las conexiones SQLite activan `PRAGMA foreign_keys = ON`.
2. **Validación de Clave Foránea (`cliente_id`):** Al crear una reparación, se verifica previamente la existencia del cliente; si no existe, se retorna `400 Bad Request`.
3. **Restricción de Borrado en Cascada Inversa:** No se permite eliminar un cliente que cuente con reparaciones asociadas. Retorna `400 Bad Request`.
4. **Consultas 100% Parametrizadas:** Toda interacción SQL utiliza marcadores `?` para prevenir vulnerabilidades de inyección SQL (cero f-strings en sentencias SQL).
5. **Cifrado Robusto:** Contraseñas protegidas mediante algoritmo `bcrypt` con sal aleatoria.
6. **Autenticación JWT:** Tokens firmados digitalmente mediante algoritmo `HS256` con tiempo de caducidad.
7. **Control de Acceso Basado en Roles (RBAC):** La eliminación de clientes está reservada exclusivamente para usuarios con rol `admin`.

---

## 🧪 7. Pruebas Automatizadas

El proyecto incluye un script de pruebas que verifica automáticamente los 8 escenarios solicitados por la guía:

```bash
python test_api.py
```

---

## 📂 8. Estructura del Código Fuente

```text
FAST_API_TALLER/
├── database.py              # Conexión SQLite, creación de tablas y sembrado
├── main.py                  # Aplicación FastAPI con lifespan y routers
├── schemas.py               # Modelos Pydantic de entrada/salida y validaciones
├── seguridad.py             # Hashes bcrypt, JWT y dependencias de roles
├── requirements.txt         # Dependencias del proyecto
├── .gitignore               # Exclusiones de Git (venv/, *.db, .env)
├── test_api.py              # Suite de pruebas automatizadas
├── README.md                # Documentación del proyecto
├── GA6-AA1-EV01.md          # Evidencia 1: Reflexión inicial y alcance
├── GA6-AA2-EV02.md          # Evidencia 2: Diccionario de datos y diseño
├── GA6-AA4-EV04_pruebas.md  # Evidencia 4: Matriz de pruebas de 8 escenarios
└── SUSTENTACION.md          # Guía para la sustentación oral de 10 min
```

---

## 👨‍💻 Autor
* **Aprendiz:** Jefferson Steven Blandón Gómez
* **Programa:** Análisis y Desarrollo de Software (ADSO) - Ficha 3169892
* **Regional:** SENA CTMA - Antioquia