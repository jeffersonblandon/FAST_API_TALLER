"""
Script de verificacion y pruebas automatizadas para la API REST del Taller de Reparaciones.
Valida los 8 escenarios requeridos por la guia GA6-AA4-EV04:
1. Codigos 200 (OK - Listados y lecturas por ID)
2. Codigos 201 (Created - Registro de cliente, reparacion y usuario)
3. Codigos 400 (Bad Request - Clave foranea inexistente, cedula duplicada, eliminar cliente con reparaciones)
4. Codigos 401 (Unauthorized - Peticion a ruta protegida sin token o con credenciales invalidas)
5. Codigos 403 (Forbidden - Operacion de borrado de cliente intentada por un tecnico)
6. Codigos 404 (Not Found - Recursos inexistentes)
7. Codigos 422 (Unprocessable Entity - Fallas de validacion Pydantic)
8. Consulta JOIN (GET /clientes/{id}/reparaciones con datos anidados)
"""

import urllib.request
import urllib.parse
import urllib.error
import json
import time

BASE_URL = "http://127.0.0.1:8000"


def hacer_peticion(metodo, ruta, datos=None, token=None, es_form=False):
    url = f"{BASE_URL}{ruta}"
    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    cuerpo = None
    if datos is not None:
        if es_form:
            cuerpo = urllib.parse.urlencode(datos).encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            cuerpo = json.dumps(datos).encode("utf-8")
            headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=cuerpo, headers=headers, method=metodo)

    try:
        with urllib.request.urlopen(req) as resp:
            status_code = resp.getcode()
            respuesta_bytes = resp.read()
            respuesta_json = json.loads(respuesta_bytes.decode("utf-8")) if respuesta_bytes else {}
            return status_code, respuesta_json
    except urllib.error.HTTPError as e:
        status_code = e.code
        respuesta_bytes = e.read()
        try:
            respuesta_json = json.loads(respuesta_bytes.decode("utf-8"))
        except Exception:
            respuesta_json = {"error_raw": respuesta_bytes.decode("utf-8", errors="ignore")}
        return status_code, respuesta_json


def ejecutar_pruebas():
    print("=" * 70)
    print(">>> INICIANDO BATERIA DE PRUEBAS AUTOMATIZADAS - GA6 FASTAPI TALLER <<<")
    print("=" * 70)

    # 1. Verificar Endpoint Raiz
    status, res = hacer_peticion("GET", "/")
    assert status == 200, f"Error en raiz: {status}"
    print(f"[PASO 1] [200 OK] Endpoint Raiz operativo: {res.get('mensaje')}")

    # 2. Login como Administrador y como Tecnico
    status, res_admin = hacer_peticion("POST", "/usuarios/login", {"username": "admin@taller.com", "password": "admin123"}, es_form=True)
    assert status == 200, f"Error en login admin: {res_admin}"
    token_admin = res_admin["access_token"]
    print(f"[PASO 2] [200 OK] Login Admin exitoso. Token generado para: {res_admin['usuario']['nombre']}")

    status, res_tecnico = hacer_peticion("POST", "/usuarios/login", {"username": "tecnico@taller.com", "password": "tecnico123"}, es_form=True)
    assert status == 200, f"Error en login tecnico: {res_tecnico}"
    token_tecnico = res_tecnico["access_token"]
    print(f"[PASO 2] [200 OK] Login Tecnico exitoso. Token generado para: {res_tecnico['usuario']['nombre']}")

    # 3. Escenario 401 Unauthorized: Intentar crear cliente sin token
    status, res = hacer_peticion("POST", "/clientes", {
        "nombre": "Sin Token",
        "telefono": "3000000000",
        "cedula": "999999999",
        "correo": "sintoken@example.com"
    })
    assert status == 401, f"Se esperaba 401 pero se obtuvo: {status}"
    print(f"[PASO 3] [401 UNAUTHORIZED] Creacion sin token rechazada correctamente: {res.get('detail')}")

    # 4. Escenario 401 Unauthorized: Login con password incorrecto
    status, res = hacer_peticion("POST", "/usuarios/login", {"username": "admin@taller.com", "password": "password_incorrecta"}, es_form=True)
    assert status == 401, f"Se esperaba 401 pero se obtuvo: {status}"
    print(f"[PASO 4] [401 UNAUTHORIZED] Login con password erroneo rechazado: {res.get('detail')}")

    # 5. Escenario 201 Created: Registrar nuevo cliente autenticado
    timestamp = int(time.time())
    cedula_nueva = f"CC-{timestamp}"
    status, res_cliente = hacer_peticion("POST", "/clientes", {
        "nombre": "Andres Felipe Restrepo",
        "telefono": "3124567890",
        "cedula": cedula_nueva,
        "correo": f"andres_{timestamp}@example.com"
    }, token=token_tecnico)
    assert status == 201, f"Error creando cliente: {res_cliente}"
    id_nuevo_cliente = res_cliente["id"]
    print(f"[PASO 5] [201 CREATED] Cliente creado con exito ID {id_nuevo_cliente} ({res_cliente['nombre']})")

    # 6. Escenario 400 Bad Request: Cedula duplicada
    status, res = hacer_peticion("POST", "/clientes", {
        "nombre": "Cliente Duplicado",
        "telefono": "3001112233",
        "cedula": cedula_nueva,
        "correo": "otro@example.com"
    }, token=token_tecnico)
    assert status == 400, f"Se esperaba 400 por duplicado pero se obtuvo: {status}"
    print(f"[PASO 6] [400 BAD REQUEST] Cedula duplicada interceptada correctamente: {res.get('detail')}")

    # 7. Escenario 400 Bad Request: Integridad Referencial al crear reparacion con cliente inexistente
    status, res = hacer_peticion("POST", "/reparaciones", {
        "cliente_id": 999999,
        "dispositivo": "Celular",
        "marca": "Motorola",
        "modelo": "Moto G60",
        "problema_reportado": "Pantalla no enciende",
        "diagnostico": "Revision pendiente",
        "estado": "Recibido",
        "costo": 150000.0,
        "fecha_ingreso": "2026-08-27 10:00:00"
    }, token=token_tecnico)
    assert status == 400, f"Se esperaba 400 pero se obtuvo: {status}"
    print(f"[PASO 7] [400 BAD REQUEST] Creacion con cliente inexistente rechazada: {res.get('detail')}")

    # 8. Escenario 201 Created: Crear reparacion valida para el nuevo cliente
    status, res_rep = hacer_peticion("POST", "/reparaciones", {
        "cliente_id": id_nuevo_cliente,
        "dispositivo": "Celular",
        "marca": "Samsung",
        "modelo": "Galaxy A54",
        "problema_reportado": "Puerto de carga no hace contacto",
        "diagnostico": "Reemplazo de placa sub-board",
        "estado": "En diagnóstico",
        "costo": 95000.0,
        "fecha_ingreso": "2026-08-27 11:30:00"
    }, token=token_tecnico)
    assert status == 201, f"Error creando reparacion: {res_rep}"
    id_nueva_rep = res_rep["id"]
    print(f"[PASO 8] [201 CREATED] Reparacion creada con exito ID {id_nueva_rep} para cliente ID {id_nuevo_cliente}")

    # 9. Escenario 200 OK: Consulta JOIN de cliente con reparaciones
    status, res_join = hacer_peticion("GET", f"/clientes/{id_nuevo_cliente}/reparaciones")
    assert status == 200, f"Error en JOIN: {res_join}"
    assert len(res_join["reparaciones"]) >= 1, "Debe tener al menos una reparacion anidada"
    print(f"[PASO 9] [200 OK] Consulta JOIN exitosa: Cliente '{res_join['nombre']}' tiene {len(res_join['reparaciones'])} reparacion(es) anidada(s)")

    # 10. Escenario 400 Bad Request: Integridad Referencial al borrar cliente con reparaciones
    status, res = hacer_peticion("DELETE", f"/clientes/{id_nuevo_cliente}", token=token_admin)
    assert status == 400, f"Se esperaba 400 pero se obtuvo: {status}"
    print(f"[PASO 10] [400 BAD REQUEST] Bloqueo de borrado de cliente con reparaciones activas: {res.get('detail')}")

    # 11. Escenario 403 Forbidden: Tecnico intenta borrar un cliente
    status, res = hacer_peticion("DELETE", f"/clientes/{id_nuevo_cliente}", token=token_tecnico)
    assert status == 403, f"Se esperaba 403 pero se obtuvo: {status}"
    print(f"[PASO 11] [403 FORBIDDEN] Operacion de borrado denegada a rol tecnico: {res.get('detail')}")

    # 12. Escenario 200 OK: Borrar la reparacion primero
    status, res = hacer_peticion("DELETE", f"/reparaciones/{id_nueva_rep}", token=token_tecnico)
    assert status == 200, f"Error al borrar reparacion: {res}"
    print(f"[PASO 12] [200 OK] Reparacion ID {id_nueva_rep} eliminada con exito")

    # 13. Escenario 200 OK: Ahora el administrador si puede borrar al cliente (sin reparaciones)
    status, res = hacer_peticion("DELETE", f"/clientes/{id_nuevo_cliente}", token=token_admin)
    assert status == 200, f"Error al borrar cliente como admin: {res}"
    print(f"[PASO 13] [200 OK] Cliente ID {id_nuevo_cliente} eliminado por el Administrador exitosamente")

    # 14. Escenario 404 Not Found: Consultar cliente recien eliminado
    status, res = hacer_peticion("GET", f"/clientes/{id_nuevo_cliente}")
    assert status == 404, f"Se esperaba 404 pero se obtuvo: {status}"
    print(f"[PASO 14] [404 NOT FOUND] Cliente no encontrado verificado: {res.get('detail')}")

    # 15. Escenario 422 Unprocessable Entity: Validacion Pydantic (costo negativo o campo faltante)
    status, res = hacer_peticion("POST", "/reparaciones", {
        "cliente_id": 1,
        "dispositivo": "C",
        "marca": "S",
        "modelo": "",
        "problema_reportado": "x",
        "estado": "EstadoInvalido",
        "costo": -5000.0,
        "fecha_ingreso": "2026-08-27"
    }, token=token_tecnico)
    assert status == 422, f"Se esperaba 422 pero se obtuvo: {status}"
    print(f"[PASO 15] [422 UNPROCESSABLE ENTITY] Validacion Pydantic activada ante datos invalidos")

    print("=" * 70)
    print(">>> TODAS LAS PRUEBAS (15/15) PASARON SATISFACTORIAMENTE! <<<")
    print("=" * 70)


if __name__ == "__main__":
    ejecutar_pruebas()

