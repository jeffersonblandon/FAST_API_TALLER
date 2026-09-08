# 🎤 Guía de Preparación para la Sustentación Oral (10 Minutos)

**Programa:** Análisis y Desarrollo de Software (ADSO) - Ficha 3169892  
**Proyecto:** API REST para Gestión de Taller de Reparación de Celulares  
**Aprendiz:** Jefferson Steven Blandón Gómez  
**Instructor Evaluador:** Mateo Arroyave  

---

## ⏱️ Estructura Recomendada de la Exposición (10 Minutos)

| Minuto | Bloque | Contenido Clave |
|---|---|---|
| **00:00 - 02:00** | **Introducción y Dominio** | Presentación del problema real (taller de barrio), actores y frase de alcance. |
| **02:00 - 04:30** | **Modelo de Datos y Arquitectura** | Explicación del MER (1:N entre clientes y reparaciones), diccionario de datos, persistencia SQLite y estructura modular de carpetas. |
| **04:30 - 07:30** | **Demostración en Vivo (/docs)** | Flujo en vivo en Swagger UI: Login JWT, creación de cliente, orden de servicio, consulta JOIN y validación de errores (400, 401, 403, 404). |
| **07:30 - 09:00** | **Seguridad e Integridad Referencial** | Justificación del uso de bcrypt, JWT, prevención de SQL Injection con consultas parametrizadas `?` y regla de borrado con dependientes. |
| **09:00 - 10:00** | **Conclusiones y Próximos Pasos** | Qué falta para producción (ORM, tests pytest, despliegue en nube) y cierre. |

---

## 💬 Preguntas Técnicas Frecuentes del Instructor y Respuestas

### 1. ¿Qué problema resuelve su API y para quién?
> **Respuesta:**  
> "Esta API resuelve el descontrol y la pérdida de información que sufren los talleres de reparación de celulares al usar talonarios de papel o WhatsApp. Permite a los técnicos y administradores llevar la trazabilidad exacta de los dispositivos que ingresan (falla reportada, diagnóstico, estados desde 'Recibido' hasta 'Entregado' y costos) asociados de forma ordenada a cada cliente."

### 2. ¿Por qué modeló las tablas así y qué pasaría si cambiara la relación?
> **Respuesta:**  
> "Se definió una relación de **Uno a Muchos (1:N)** entre `clientes` (entidad fuerte) y `reparaciones` (entidad dependiente) porque un mismo cliente puede traer múltiples celulares o equipos a lo largo del tiempo, pero cada orden de servicio corresponde a un único titular responsable.  
> Si la relación fuera 1:1, limitaríamos al cliente a una sola reparación en toda su historia. Si fuera N:N, implicaría que un mismo dispositivo pertenece a múltiples clientes independientes al mismo tiempo, lo cual no refleja la realidad del negocio y complicaría innecesariamente el modelo con una tabla intermedia."

### 3. ¿Cómo protegió las operaciones sensibles y qué ocurre si alguien intenta usarlas sin token?
> **Respuesta:**  
> "Se implementó un esquema de seguridad estándar con dos pilares:
> 1. **Cifrado de contraseñas:** Uso de `bcrypt` con sal aleatoria, de modo que en la base de datos `taller.db` nunca se almacene texto plano.
> 2. **Autenticación y RBAC con JWT:** Al hacer login en `/usuarios/login`, se emite un token firmado digitalmente con clave secreta y algoritmo `HS256`. Las rutas sensibles inyectan la dependencia `Depends(seguridad.obtener_usuario_actual)`. Si no se envía el token o es inválido, FastAPI responde inmediatamente con `401 Unauthorized`.
> 3. **Roles de Usuario:** Para operaciones críticas como eliminar clientes (`DELETE /clientes/{id}`), se usa la dependencia `Depends(seguridad.requerir_admin)`, la cual verifica el campo `rol` del token y rechaza con `403 Forbidden` si un usuario común o técnico intenta ejecutarla."

### 4. ¿Cómo previene ataques de Inyección SQL y cómo garantiza la integridad referencial?
> **Respuesta:**  
> "1. **Prevención de SQL Injection:** El 100% de las sentencias SQL en el código utilizan marcadores posicionales `?` (`cursor.execute('... WHERE id = ?', (id,))`). Jamás se utiliza interpolación de cadenas (f-strings) ni concatenación en las consultas.  
> 2. **Integridad Referencial:** En `database.py` se activa explícitamente `PRAGMA foreign_keys = ON`. Además, a nivel de lógica de aplicación, la API valida que un `cliente_id` exista antes de crear una reparación (retornando `400 Bad Request` si no existe) y prohíbe eliminar un cliente que tenga reparaciones asociadas."

### 5. ¿Cómo funciona la consulta con JOIN y qué ventaja ofrece?
> **Respuesta:**  
> "El endpoint `GET /clientes/{id}/reparaciones` realiza una consulta `LEFT JOIN` entre `clientes` y `reparaciones` en una sola ejecución a la base de datos. Esto evita el problema de las 'N+1 consultas' (hacer un SELECT para el cliente y luego otro SELECT por cada reparación), optimizando el uso de I/O y devolviendo un objeto JSON estructurado con el cliente y el arreglo anidado de sus reparaciones."

### 6. ¿Qué le falta al proyecto para poder usarse en un entorno de producción real?
> **Respuesta:**  
> "Para llegar a producción industrial, los pasos siguientes son:
> 1. Migrar de consultas SQL manuales a un ORM como **SQLAlchemy** con migraciones gestionadas por **Alembic**.
> 2. Implementar inyección de dependencias para la sesión de base de datos (`yield db`).
> 3. Implementar pruebas unitarias y de integración automatizadas con **pytest** y `httpx`.
> 4. Gestionar variables de entorno sensibles (`SECRET_KEY`, `DATABASE_URL`) mediante archivos `.env` y librerías como `pydantic-settings`.
> 5. Contenerizar la aplicación con **Docker** y desplegarla en un servicio en la nube (AWS, GCP o Render)."

---

## 🎯 Guion Paso a Paso para la Demostración en Vivo (/docs)

1. **Abrir el navegador:** Ir a `http://127.0.0.1:8000/docs`.
2. **Mostrar la documentación Swagger:** Señalar el título, descripción y los tres grupos de rutas (`Usuarios y Autenticación`, `Clientes`, `Reparaciones`).
3. **Paso 1 - Autenticación:** 
   - Ejecutar `POST /usuarios/login` con `admin@taller.com` / `admin123`.
   - Copiar el `access_token` o dar clic en el botón verde **"Authorize"** en la parte superior y pegar el token.
4. **Paso 2 - Crear Cliente:** 
   - Ejecutar `POST /clientes` creando un nuevo cliente (`201 Created`).
   - Mostrar cómo al reenviar la misma cédula responde `400 Bad Request` (duplicado).
5. **Paso 3 - Crear Reparación:** 
   - Ejecutar `POST /reparaciones` asociándola al cliente recién creado (`201 Created`).
   - Demostrar el intento con un `cliente_id: 9999` y mostrar el error `400 Bad Request`.
6. **Paso 4 - Probar el JOIN:** 
   - Ejecutar `GET /clientes/{id}/reparaciones` y mostrar la respuesta JSON con las reparaciones anidadas.
7. **Paso 5 - Probar Seguridad y Roles:** 
   - Autenticarse como técnico (`tecnico@taller.com` / `tecnico123`).
   - Intentar `DELETE /clientes/{id}` y mostrar la respuesta `403 Forbidden`.
   - Autenticarse como admin y mostrar el bloqueo `400 Bad Request` al intentar borrar un cliente con reparaciones activas.
   - Eliminar primero la reparación y luego eliminar el cliente exitosamente (`200 OK`).

