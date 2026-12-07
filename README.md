# Telecom Transandina – Auditoría y respaldo de configuraciones

Autor: Christopher Rifo

Script en Python que se conecta por SSH (Netmiko) a los nodos regionales,
verifica si el cifrado de contraseñas está activo, respalda la `running-config`
con fecha y hora, y registra cada evento en `auditoria_telecom.log`.

## Archivos
| Archivo | Contenido |
|---|---|
| `respaldo_auditoria_red.py` | Script de auditoría y respaldo |
| `Tarea2_Telecom_Transandina.ipynb` | Cuaderno de Google Colab con el script y la simulación de routers (`unittest.mock`) |
| `.env.example` | Plantilla de variables de entorno, sin valores reales |
| `evidencias/` | Capturas de la ejecución |

## Requisitos
- Python 3.8 o superior
- `pip install -r requirements.txt`

## Credenciales
El código **no** contiene contraseñas. Se leen desde variables de entorno
(`NET_USER`, `NET_PASS`, `NET_SECRET`). Si faltan, el script registra un mensaje
CRITICAL y se detiene.

## Ejecución con routers reales
```bash
export NET_USER=auditor
export NET_PASS='********'
python respaldo_auditoria_red.py
```

## Ejecución en laboratorio (Google Colab)
Subir `Tarea2_Telecom_Transandina.ipynb` a Colab y usar *Entorno de ejecución → Ejecutar todas*.
La celda 4 reemplaza a `ConnectHandler` con un objeto simulado: el Router Norte no tiene
cifrado (genera alerta), el Router Centro está conforme y el Router Sur simula un timeout.

## Salidas
- `respaldos_red/backup_<NODO>_<AAAAMMDD_HHMMSS>.cfg`
- `auditoria_telecom.log` (fecha | nivel | mensaje)

## Flujo de trabajo del equipo
1. Crear una rama: `git checkout -b mejora/<descripcion>`
2. Commits pequeños y descriptivos
3. Pull Request revisado antes de fusionar en `main`
4. Volver a una versión estable si algo falla: `git revert <commit>`
