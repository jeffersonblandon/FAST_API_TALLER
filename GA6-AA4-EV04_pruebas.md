# GA6-AA4-EV04 – Informe de Evidencias de Prueba de la API REST

**Programa de Formación:** Análisis y Desarrollo de Software (ADSO)  
**Código del Programa:** 228118  
**Fase del Proyecto:** Ejecución  
**Actividad de Aprendizaje:** GA6-AA4-EV04 – Entrega final del proyecto y sustentación  
**Aprendiz:** Jefferson Steven Blandón Gómez  
**Centro de Formación:** Centro de Tecnología de la Manufactura Avanzada (SENA CTMA)  

### Proyecto
**API REST para la gestión de clientes y reparaciones de un taller de reparación de celulares y dispositivos móviles.**

---

## 📋 Resumen de la Matriz de Pruebas

A continuación se documentan los escenarios de prueba ejecutados contra la API REST, demostrando el cumplimiento de las operaciones CRUD, persistencia en SQLite, integridad referencial, consulta con JOIN y control de acceso por roles (RBAC).

---

## 🧪 Escenario 1: Autenticación y Emisión de Token JWT (200 OK)

* **Método y Ruta:** `POST /usuarios/login`
* **Descripción:** Inicio de sesión del usuario administrador enviando credenciales válidas.
* **Cuerpo de la Petición:**
  ```json
  {
    "username": "admin@taller.com",
    "password": "admin123"
  }
  ```
* **Código HTTP Obtenido:** `200 OK`
* **Respuesta JSON:**
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "usuario": {
      "id": 1,
      "nombre": "Administrador del Taller",
      "correo": "admin@taller.com",
      "rol": "admin"
    }
  }
  ```

---

## 🧪 Escenario 2: Registro Exitoso de Cliente (201 Created)

* **Método y Ruta:** `POST /clientes`
* **Cabecera:** `Authorization: Bearer <TOKEN>`
* **Descripción:** Creación de un nuevo cliente con datos válidos y cédula única.
* **Cuerpo de la Petición:**
  ```json
  {
    "nombre": "Andrés Felipe Restrepo",
    "telefono": "3124567890",
    "cedula": "1000000003",
    "correo": "andres.restrepo@example.com"
  }
  ```
* **Código HTTP Obtenido:** `201 Created`
* **Respuesta JSON:**
  ```json
  {
    "id": 3,
    "nombre": "Andrés Felipe Restrepo",
    "telefono": "3124567890",
    "cedula": "1000000003",
    "correo": "andres.restrepo@example.com"
  }
  ```

---

## 🧪 Escenario 3: Registro Exitoso de Orden de Reparación (201 Created)

* **Método y Ruta:** `POST /reparaciones`
* **Cabecera:** `Authorization: Bearer <TOKEN>`
* **Descripción:** Creación de una orden de servicio técnico asociada a un cliente existente (`cliente_id: 3`).
* **Cuerpo de la Petición:**
  ```json
  {
    "cliente_id": 3,
    "dispositivo": "Celular",
    "marca": "Samsung",
    "modelo": "Galaxy A54",
    "problema_reportado": "Puerto de carga no hace contacto",
    "diagnostico": "Reemplazo de placa sub-board",
    "estado": "En diagnóstico",
    "costo": 95000.0,
    "fecha_ingreso": "2026-08-27 11:30:00",
    "fecha_entrega": null
  }
  ```
* **Código HTTP Obtenido:** `201 Created`
* **Respuesta JSON:**
  ```json
  {
    "id": 4,
    "cliente_id": 3,
    "dispositivo": "Celular",
    "marca": "Samsung",
    "modelo": "Galaxy A54",
    "problema_reportado": "Puerto de carga no hace contacto",
    "diagnostico": "Reemplazo de placa sub-board",
    "estado": "En diagnóstico",
    "costo": 95000.0,
    "fecha_ingreso": "2026-08-27 11:30:00",
    "fecha_entrega": null
  }
  ```

---

## 🧪 Escenario 4: Consulta Relacionada con JOIN (200 OK)

* **Método y Ruta:** `GET /clientes/1/reparaciones`
* **Descripción:** Recupera la información completa del cliente junto con el listado anidado de todas sus reparaciones mediante una sola sentencia SQL con cláusula `LEFT JOIN`.
* **Código HTTP Obtenido:** `200 OK`
* **Respuesta JSON:**
  ```json
  {
    "id": 1,
    "nombre": "Juan Pérez",
    "telefono": "3001234567",
    "cedula": "1000000001",
    "correo": "juan.perez@example.com",
    "reparaciones": [
      {
        "id": 1,
        "cliente_id": 1,
        "dispositivo": "Celular",
        "marca": "Samsung",
        "modelo": "Galaxy S21",
        "problema_reportado": "Pantalla rota tras caída",
        "diagnostico": "Se requiere cambio de módulo display completo",
        "estado": "En reparación",
        "costo": 250000.0,
        "fecha_ingreso": "2026-08-25 09:30:00",
        "fecha_entrega": null
      },
      {
        "id": 2,
        "cliente_id": 1,
        "dispositivo": "Tablet",
        "marca": "Apple",
        "modelo": "iPad Air 4",
        "problema_reportado": "No carga la batería",
        "diagnostico": "Pin de carga sulfatado, limpieza y reemplazo de puerto",
        "estado": "Listo para entregar",
        "costo": 120000.0,
        "fecha_ingreso": "2026-08-24 14:15:00",
        "fecha_entrega": null
      }
    ]
  }
  ```

---

## 🧪 Escenario 5: Error 400 Bad Request (Integridad Referencial - Cliente Inexistente)

* **Método y Ruta:** `POST /reparaciones`
* **Cabecera:** `Authorization: Bearer <TOKEN>`
* **Descripción:** Intento de registrar una reparación para un `cliente_id: 9999` que no existe en la base de datos.
* **Cuerpo de la Petición:**
  ```json
  {
    "cliente_id": 9999,
    "dispositivo": "Celular",
    "marca": "Motorola",
    "modelo": "Moto G60",
    "problema_reportado": "Pantalla no enciende",
    "diagnostico": null,
    "estado": "Recibido",
    "costo": 150000.0,
    "fecha_ingreso": "2026-08-27 10:00:00"
  }
  ```
* **Código HTTP Obtenido:** `400 Bad Request`
* **Respuesta JSON:**
  ```json
  {
    "detail": "El cliente con ID 9999 no existe en el sistema. Debe registrar el cliente previamente."
  }
  ```

---

## 🧪 Escenario 6: Error 400 Bad Request (Integridad Referencial - Borrado con Dependientes)

* **Método y Ruta:** `DELETE /clientes/1`
* **Cabecera:** `Authorization: Bearer <TOKEN_ADMIN>`
* **Descripción:** Intento de eliminar un cliente que tiene órdenes de reparación activas asociadas.
* **Código HTTP Obtenido:** `400 Bad Request`
* **Respuesta JSON:**
  ```json
  {
    "detail": "No se puede eliminar el cliente porque tiene 2 reparación(es) asociada(s). Elimine primero las reparaciones."
  }
  ```

---

## 🧪 Escenario 7: Error 401 Unauthorized (Petición sin Token)

* **Método y Ruta:** `POST /clientes`
* **Cabecera:** Ninguna (Sin token de autorización)
* **Descripción:** Intento de ejecutar una operación protegida sin haber iniciado sesión.
* **Cuerpo de la Petición:**
  ```json
  {
    "nombre": "Cliente Anónimo",
    "telefono": "3000000000",
    "cedula": "999999999",
    "correo": "anonimo@example.com"
  }
  ```
* **Código HTTP Obtenido:** `401 Unauthorized`
* **Respuesta JSON:**
  ```json
  {
    "detail": "Not authenticated"
  }
  ```

---

## 🧪 Escenario 8: Error 403 Forbidden (Control de Acceso por Roles - RBAC)

* **Método y Ruta:** `DELETE /clientes/3`
* **Cabecera:** `Authorization: Bearer <TOKEN_TECNICO>`
* **Descripción:** Un usuario con rol `tecnico` intenta ejecutar la eliminación de un cliente (operación reservada exclusivamente para administradores).
* **Código HTTP Obtenido:** `403 Forbidden`
* **Respuesta JSON:**
  ```json
  {
    "detail": "Acceso denegado: esta operación está reservada exclusivamente para administradores"
  }
  ```

---

## 🧪 Escenario 9: Error 404 Not Found (Recurso Inexistente)

* **Método y Ruta:** `GET /clientes/8888`
* **Descripción:** Consulta de un identificador de cliente que no se encuentra en la base de datos.
* **Código HTTP Obtenido:** `404 Not Found`
* **Respuesta JSON:**
  ```json
  {
    "detail": "Cliente con ID 8888 no encontrado"
  }
  ```

---

## 🧪 Escenario 10: Error 422 Unprocessable Entity (Validación Pydantic)

* **Método y Ruta:** `POST /reparaciones`
* **Cabecera:** `Authorization: Bearer <TOKEN>`
* **Descripción:** Envío de un costo negativo (`-5000.0`) y un estado no admitido en el dominio.
* **Cuerpo de la Petición:**
  ```json
  {
    "cliente_id": 1,
    "dispositivo": "C",
    "marca": "S",
    "modelo": "",
    "problema_reportado": "x",
    "estado": "EstadoInvalido",
    "costo": -5000.0,
    "fecha_ingreso": "2026-08-27"
  }
  ```
* **Código HTTP Obtenido:** `422 Unprocessable Entity`
* **Respuesta JSON:**
  ```json
  {
    "detail": [
      {
        "type": "greater_than_equal",
        "loc": ["body", "costo"],
        "msg": "Input should be greater than or equal to 0",
        "input": -5000.0,
        "ctx": {"ge": 0.0}
      },
      {
        "type": "literal_error",
        "loc": ["body", "estado"],
        "msg": "Input should be 'Recibido', 'En diagnóstico', 'En reparación', 'Listo para entregar' or 'Entregado'",
        "input": "EstadoInvalido"
      }
    ]
  }
  ```

