# GA6-AA1-EV01 – Reflexión: ¿Qué problema vale la pena resolver?

**Programa de Formación:** Análisis y Desarrollo de Software (ADSO)  
**Código del Programa:** 228118  
**Fase del Proyecto:** Ejecución  
**Actividad de Aprendizaje:** GA6-AA1-EV01 – Reflexión sobre el problema y el alcance del proyecto  
**Aprendiz:** Jefferson Steven Blandón Gómez  
**Centro de Formación:** Centro de Tecnología de la Manufactura Avanzada (SENA CTMA)  

---

## 1. Observación del Entorno (5 Situaciones Reales)

A partir de la observación de situaciones cotidianas que carecen de sistematización y operan mediante métodos manuales (cuadernos, hojas de cálculo sueltas o chats de mensajería), se identificaron los siguientes casos:

1. **Taller de reparación y servicio técnico de celulares de barrio:** El registro de clientes, equipos recibidos, diagnósticos preliminares, estado de reparación y costos se anota en talonarios de papel y libretas.
2. **Control de préstamos de libros en la biblioteca comunitaria:** El registro de devoluciones, fechas límite y usuarios morosos se realiza en un cuaderno sin alertas automáticas ni trazabilidad.
3. **Gestión de citas y turnos en una barbería:** Los clientes agendan por WhatsApp sin un control centralizado, lo que ocasiona cruces de horarios y tiempos muertos.
4. **Control de asistencia y pagos en una escuela deportiva juvenil:** Los registros de asistencia y mensualidades se llevan en hojas de cálculo desactualizadas, perdiendo el control de cartera.
5. **Toma de pedidos en un restaurante de comidas rápidas:** Las comandas se pasan en papelitos a la cocina, generando errores en los pedidos y retrasos en horas pico.

---

## 2. Selección y Descripción del Problema

### Situación Seleccionada: Taller de Reparación de Celulares y Dispositivos Móviles

- **¿Quién sufre hoy este problema?**  
  El administrador y los técnicos de reparación del taller, así como los clientes que dejan sus dispositivos.
  
- **¿Cómo lo resuelven actualmente?**  
  Utilizan talonarios de papel (recibos manuales) donde anotan el nombre del cliente, número de contacto, modelo del celular, falla reportada y un valor estimado.

- **¿Qué se les pierde o complica por no tener un sistema?**
  - **Pérdida de trazabilidad:** No se sabe en qué fase está el equipo (`Recibido`, `En diagnóstico`, `En reparación`, `Listo para entregar`, `Entregado`) sin buscar físicamente el equipo en las estanterías o revisar hojas sueltas.
  - **Pérdida de información de contacto:** En ocasiones los números quedan mal escritos o ilegibles en el papel, impidiendo notificar al cliente oportunamente.
  - **Falta de historial de servicios:** Si un cliente regresa por garantía o una nueva falla, no existe un registro histórico inmediato de qué reparaciones previas se le han realizado a sus dispositivos.
  - **Descontrol financiero:** Dificultad para consultar rápidamente el valor cobrado y el total de reparaciones realizadas.

---

## 3. Identificación de Entidades Principales

Para cumplir con la regla de un alcance cerrado, funcional y con integridad referencial, se definen dos entidades principales relacionadas entre sí (1 a N):

1. **Entidad Principal: `clientes`**  
   Representa a las personas naturales o jurídicas que solicitan servicios en el taller. Es la entidad fuerte e independiente.
   - Datos clave: Identificador único, nombre completo, teléfono de contacto, número de cédula (única) y correo electrónico.

2. **Entidad Dependiente: `reparaciones`**  
   Representa la orden de servicio o ficha técnica del dispositivo que ingresa al taller. Depende estrictamente de la existencia de un cliente (`cliente_id`).
   - Datos clave: Identificador de la reparación, clave foránea al cliente (`cliente_id`), tipo de dispositivo, marca, modelo, problema reportado, diagnóstico técnico, estado actual del proceso, costo de la reparación, fecha de ingreso y fecha de entrega.

---

## 4. Actores y Permisos del Sistema

| Actor | Rol en el Negocio | Permisos en la API | Justificación del Negocio |
|---|---|---|---|
| **Público / Consulta General** | Clientes o usuarios externos | `GET /clientes`, `GET /clientes/{id}`, `GET /reparaciones`, `GET /reparaciones/{id}`, `GET /clientes/{id}/reparaciones` | Permite consultar la información básica y el estado general de las reparaciones y clientes sin fricción. |
| **Técnico / Usuario Autenticado** | Personal operativo del taller | `POST /clientes`, `PUT /clientes/{id}`, `POST /reparaciones`, `PUT /reparaciones/{id}`, `DELETE /reparaciones/{id}` | Debe registrar nuevos clientes, ingresar equipos al taller, actualizar diagnósticos, cambiar estados de reparación y registrar costos tras identificarse de forma segura. |
| **Administrador** | Dueño o jefe del taller | Todas las anteriores + `DELETE /clientes/{id}` + gestión de usuarios | La eliminación de clientes es una operación crítica que impacta la base histórica del negocio; por ende, queda restringida exclusivamente a la administración. |

---

## 5. Frase de Alcance del Proyecto

> **«Mi API permite a los técnicos y administradores gestionar clientes y reparaciones, de modo que puedan llevar el control de los ingresos de dispositivos, diagnósticos y entregas sin perder información en registros manuales.»**

---

## 6. Lista Explícita de Exclusiones ("Versión 2")

Siguiendo la regla de alcance del proyecto integrador (MVP centrado en dos entidades relacionadas y un módulo de autenticación seguro), se deja fuera de este entregable lo siguiente:

1. ❌ Módulo de inventario y stock de repuestos (pantallas, baterías, pines de carga).
2. ❌ Pasarela de pagos en línea (PSE, tarjetas de crédito, Wompi).
3. ❌ Envío automático de notificaciones por SMS o WhatsApp al cliente cuando el equipo esté listo.
4. ❌ Carga y almacenamiento de fotografías del estado físico del dispositivo recibido.
5. ❌ Módulo de facturación electrónica DIAN.
6. ❌ Interfaz gráfica de usuario web o móvil (Frontend).

