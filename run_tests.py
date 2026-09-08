import subprocess
import time
import sys
import socket
import os

python_exe = os.path.abspath(os.path.join("venv", "Scripts", "python.exe"))
test_script = os.path.abspath("test_api.py")

print(f"Usando interprete: {python_exe}")

# Iniciar servidor Uvicorn en subproceso
proc = subprocess.Popen([
    python_exe, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"
])

def esperar_puerto(host="127.0.0.1", port=8000, timeout=10):
    inicio = time.time()
    while time.time() - inicio < timeout:
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except (ConnectionRefusedError, OSError):
            time.sleep(0.5)
    return False

try:
    print("Esperando a que el servidor FastAPI levante en el puerto 8000...")
    if not esperar_puerto():
        raise RuntimeError("El servidor no respondio en el puerto 8000 a tiempo.")
    
    print("Servidor listo! Ejecutando pruebas...")
    resultado = subprocess.run([python_exe, test_script], capture_output=True, text=True)
    print(resultado.stdout)
    if resultado.stderr:
        print("STDERR:\n", resultado.stderr)
    
    if resultado.returncode != 0:
        sys.exit(1)
    print(">>> TODAS LAS PRUEBAS COMPLETADAS CON EXITO <<<")
finally:
    print("Deteniendo servidor...")
    proc.terminate()
    proc.wait()

