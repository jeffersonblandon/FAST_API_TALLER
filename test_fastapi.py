"""
Suite de Pruebas Unitarias y de Integracion en Proceso para la API REST del Taller
Utiliza FastAPI TestClient (Starlette / HTTPX) para validar todos los endpoints sin depender de sockets de red.
"""

import time
from fastapi.testclient import TestClient
import database
from main import app

# Inicializar cliente de pruebas (ejecuta el lifespan y crea tablas/sembrado)
client = TestClient(app)


def test_todo_el_flujo_ga6():
    print("\n" + "=" * 70)
    print(">>> EJECUTANDO PRUEBAS DE INTEGRACION CON TESTCLIENT (FASTAPI) <<<")
    print("=" * 70)

    # 1. Endpoint Raiz
    resp = client.get("/")
    assert resp.status_code == 200, f"Error en raiz: {resp.text}"
    print(f"[OK] 1. GET / -> 200 OK: {resp.json().get('mensaje')}")

    # 2. Login Admin
    resp_admin = client.post("/usuarios/login", data={"username": "admin@taller.com", "password": "admin123"})
    assert resp_admin.status_code == 200, f"Error login admin: {resp_admin.text}"
    token_admin = resp_admin.json()["access_token"]
    print(f"[OK] 2. POST /usuarios/login (Admin) -> 200 OK: Token generado")

    # 3. Login Tecnico
    resp_tec = client.post("/usuarios/login", data={"username": "tecnico@taller.com", "password": "tecnico123"})
    assert resp_tec.status_code == 200, f"Error login tecnico: {resp_tec.text}"
    token_tecnico = resp_tec.json()["access_token"]
    print(f"[OK] 3. POST /usuarios/login (Tecnico) -> 200 OK: Token generado")

    # 4. Error 401: Peticion sin Token
    resp_unauth = client.post("/clientes", json={
        "nombre": "Sin Token",
        "telefono": "3000000000",
        "cedula": "999999999",
        "correo": "sintoken@example.com"
    })
    assert resp_unauth.status_code == 401
    print(f"[OK] 4. POST /clientes (Sin Token) -> 401 Unauthorized")

    # 5. Error 401: Login con credenciales invalidas
    resp_bad_login = client.post("/usuarios/login", data={"username": "admin@taller.com", "password": "mal"})
    assert resp_bad_login.status_code == 401
    print(f"[OK] 5. POST /usuarios/login (Clave Erronea) -> 401 Unauthorized")

    # 6. Crear Cliente Autenticado (201 Created)
    timestamp = int(time.time())
    cedula_nueva = f"CC-{timestamp}"
    resp_cli = client.post("/clientes", json={
        "nombre": "Andres Felipe Restrepo",
        "telefono": "3124567890",
        "cedula": cedula_nueva,
        "correo": f"andres_{timestamp}@example.com"
    }, headers={"Authorization": f"Bearer {token_tecnico}"})
    assert resp_cli.status_code == 201, f"Error creando cliente: {resp_cli.text}"
    id_cliente = resp_cli.json()["id"]
    print(f"[OK] 6. POST /clientes (Tecnico) -> 201 Created (ID: {id_cliente})")

    # 7. Error 400: Cedula duplicada
    resp_dup = client.post("/clientes", json={
        "nombre": "Duplicado",
        "telefono": "3001112233",
        "cedula": cedula_nueva,
        "correo": "otro@example.com"
    }, headers={"Authorization": f"Bearer {token_tecnico}"})
    assert resp_dup.status_code == 400
    print(f"[OK] 7. POST /clientes (Cedula duplicada) -> 400 Bad Request")

    # 8. Error 400: Reparacion con cliente inexistente
    resp_bad_rep = client.post("/reparaciones", json={
        "cliente_id": 999999,
        "dispositivo": "Celular",
        "marca": "Motorola",
        "modelo": "Moto G60",
        "problema_reportado": "Pantalla rota",
        "diagnostico": "Revision pendiente",
        "estado": "Recibido",
        "costo": 150000.0,
        "fecha_ingreso": "2026-08-27 10:00:00"
    }, headers={"Authorization": f"Bearer {token_tecnico}"})
    assert resp_bad_rep.status_code == 400
    print(f"[OK] 8. POST /reparaciones (Cliente inexistente) -> 400 Bad Request")

    # 9. Crear Reparacion Valida (201 Created)
    resp_rep = client.post("/reparaciones", json={
        "cliente_id": id_cliente,
        "dispositivo": "Celular",
        "marca": "Samsung",
        "modelo": "Galaxy A54",
        "problema_reportado": "Puerto de carga no hace contacto",
        "diagnostico": "Reemplazo de placa sub-board",
        "estado": "En diagnóstico",
        "costo": 95000.0,
        "fecha_ingreso": "2026-08-27 11:30:00"
    }, headers={"Authorization": f"Bearer {token_tecnico}"})
    assert resp_rep.status_code == 201, f"Error creando reparacion: {resp_rep.text}"
    id_rep = resp_rep.json()["id"]
    print(f"[OK] 9. POST /reparaciones (Valida) -> 201 Created (ID: {id_rep})")

    # 10. Consulta JOIN: Cliente con Reparaciones anidadas (200 OK)
    resp_join = client.get(f"/clientes/{id_cliente}/reparaciones")
    assert resp_join.status_code == 200, f"Error en JOIN: {resp_join.text}"
    data_join = resp_join.json()
    assert len(data_join["reparaciones"]) == 1
    print(f"[OK] 10. GET /clientes/{id_cliente}/reparaciones (JOIN) -> 200 OK (Reparaciones anidadas: {len(data_join['reparaciones'])})")

    # 11. Error 400: Intentar borrar cliente con reparaciones asociadas
    resp_del_blocked = client.delete(f"/clientes/{id_cliente}", headers={"Authorization": f"Bearer {token_admin}"})
    assert resp_del_blocked.status_code == 400
    print(f"[OK] 11. DELETE /clientes/{id_cliente} (Con reparaciones) -> 400 Bad Request")

    # 12. Error 403: Tecnico intenta borrar cliente
    resp_forbid = client.delete(f"/clientes/{id_cliente}", headers={"Authorization": f"Bearer {token_tecnico}"})
    assert resp_forbid.status_code == 403
    print(f"[OK] 12. DELETE /clientes/{id_cliente} (Rol Tecnico) -> 403 Forbidden")

    # 13. Borrar reparacion primero (200 OK)
    resp_del_rep = client.delete(f"/reparaciones/{id_rep}", headers={"Authorization": f"Bearer {token_tecnico}"})
    assert resp_del_rep.status_code == 200
    print(f"[OK] 13. DELETE /reparaciones/{id_rep} -> 200 OK")

    # 14. Ahora Admin puede borrar el cliente (200 OK)
    resp_del_cli = client.delete(f"/clientes/{id_cliente}", headers={"Authorization": f"Bearer {token_admin}"})
    assert resp_del_cli.status_code == 200
    print(f"[OK] 14. DELETE /clientes/{id_cliente} (Admin) -> 200 OK")

    # 15. Error 404: Consultar cliente recien eliminado
    resp_not_found = client.get(f"/clientes/{id_cliente}")
    assert resp_not_found.status_code == 404
    print(f"[OK] 15. GET /clientes/{id_cliente} (Inexistente) -> 404 Not Found")

    # 16. Error 422: Validacion Pydantic (costo negativo)
    resp_val_err = client.post("/reparaciones", json={
        "cliente_id": 1,
        "dispositivo": "Celular",
        "marca": "Samsung",
        "modelo": "A50",
        "problema_reportado": "Falla",
        "estado": "Recibido",
        "costo": -100.0,
        "fecha_ingreso": "2026-08-27"
    }, headers={"Authorization": f"Bearer {token_tecnico}"})
    assert resp_val_err.status_code == 422
    print(f"[OK] 16. POST /reparaciones (Costo negativo) -> 422 Unprocessable Entity")

    print("=" * 70)
    print(">>> EXITO TOTAL: TODAS LAS PRUEBAS (16/16) FUERON VALIDADAS SATISFACTORIAMENTE <<<")
    print("=" * 70)


if __name__ == "__main__":
    test_todo_el_flujo_ga6()

