"""
Módulo: respaldo_auditoria_red.py
Descripción: Script automatizado e idempotente para auditar seguridad básica y
respaldar la configuración activa (running-config) vía SSHv2 en nodos de Telecom Transandina.
Autor: Christopher Rifo
"""

import os
import logging
from datetime import datetime
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException

# 1. Configuración estructurada del sistema de registros (Logging)
#    force=True es necesario en Colab: sin él se ignora este formato y el archivo .log
logging.basicConfig(
    filename='auditoria_telecom.log',
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    force=True
)

# 2. Variables globales y obtención de credenciales
DIRECTORIO_RESPALDOS = "./respaldos_red"

# Inventario de nodos regionales a auditar
nodos_regionales = [
    {"nombre": "Router_Norte_Mineria", "ip": "192.168.10.1", "tipo": "cisco_ios"},
    {"nombre": "Router_Centro_Salud", "ip": "192.168.20.1", "tipo": "cisco_ios"},
    {"nombre": "Router_Sur_Inaccesible", "ip": "10.255.255.99", "tipo": "cisco_ios"}  # Simula falla de conexión
]


def auditar_y_respaldar(nodo, usuario=None, password=None, secret=""):
    """
    Establece conexión SSHv2, audita el cifrado de contraseñas y guarda un respaldo local
    con marca de tiempo si la conexión es exitosa. Nunca detiene la rutina ante una falla.
    """
    dispositivo = {
        'device_type': nodo['tipo'],
        'host': nodo['ip'],
        'username': usuario,
        'password': password,
        'secret': secret,
        'conn_timeout': 5  # Tiempo máximo para establecer la conexión TCP/SSH (segundos)
    }
    conexion = None

    try:
        logging.info(f"[{nodo['nombre']}] Iniciando conexión SSH hacia {nodo['ip']}...")
        print(f"Conectando a {nodo['nombre']} ({nodo['ip']})...")

        conexion = ConnectHandler(**dispositivo)
        conexion.enable()

        # Auditoría rápida: verificar si las contraseñas están cifradas
        check_cifrado = conexion.send_command("show running-config | include service password-encryption")
        if "service password-encryption" not in check_cifrado:
            logging.warning(f"[{nodo['nombre']}] ALERTA DE SEGURIDAD: Cifrado de claves desactivado.")
            print(f"[ALERTA] {nodo['nombre']}: cifrado de claves desactivado.")

        # Extracción de running-config
        running_config = conexion.send_command("show running-config")

        # Crear carpeta si no existe y guardar respaldo con timestamp
        os.makedirs(DIRECTORIO_RESPALDOS, exist_ok=True)
        fecha_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"{DIRECTORIO_RESPALDOS}/backup_{nodo['nombre']}_{fecha_str}.cfg"

        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(running_config)

        logging.info(f"[{nodo['nombre']}] Respaldo guardado exitosamente en {nombre_archivo}.")
        print(f"[OK] Respaldo completado para {nodo['nombre']}.")

    except NetmikoTimeoutException:
        mensaje_error = f"[{nodo['nombre']}] ERROR DE CONEXIÓN: Tiempo de espera (Timeout) agotado en {nodo['ip']}."
        logging.error(mensaje_error)
        print(f"[FALLO] {mensaje_error}")

    except NetmikoAuthenticationException:
        mensaje_error = f"[{nodo['nombre']}] ERROR DE AUTENTICACIÓN: Credenciales rechazadas en {nodo['ip']}."
        logging.error(mensaje_error)
        print(f"[FALLO] {mensaje_error}")

    except Exception as error_general:
        mensaje_error = f"[{nodo['nombre']}] ERROR INESPERADO: {str(error_general)}"
        logging.error(mensaje_error)
        print(f"[FALLO] {mensaje_error}")

    finally:
        # Cierre limpio de la sesión SSH aunque haya ocurrido un error
        if conexion is not None:
            conexion.disconnect()
            logging.info(f"[{nodo['nombre']}] Sesión SSH cerrada.")


def ejecutar_rutina():
    """Recorre todo el inventario y registra el inicio y el fin de la rutina obteniendo credenciales reales."""
    usuario_red = os.getenv("NET_USER")
    password_red = os.getenv("NET_PASS")
    secret_red = os.getenv("NET_SECRET", "")

    if not usuario_red or not password_red:
        logging.critical("Faltan las variables de entorno NET_USER / NET_PASS. Ejecución cancelada.")
        raise SystemExit("Defina NET_USER y NET_PASS antes de ejecutar el script en producción.")

    logging.info("=== INICIO DE RUTINA AUTOMATIZADA DE RESPALDO Y AUDITORÍA ===")
    for nodo in nodos_regionales:
        auditar_y_respaldar(nodo, usuario=usuario_red, password=password_red, secret=secret_red)
    logging.info("=== FIN DE RUTINA AUTOMATIZADA ===")


if __name__ == "__main__":
    ejecutar_rutina()
