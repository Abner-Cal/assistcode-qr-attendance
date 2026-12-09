# AssistCode · Sistema de asistencia por QR

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-backend-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-database-003B57?logo=sqlite&logoColor=white)
![ESP32-S3](https://img.shields.io/badge/ESP32--S3-hardware-E7352C?logo=espressif&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-vision-5C3EE8?logo=opencv&logoColor=white)

Sistema de toma de asistencia escolar por escaneo de códigos QR, con panel web de administración, reportes en Excel y confirmación física mediante un **ESP32-S3** (LED y buzzer).

Proyecto de electrónica de bachillerato que integra **visión por computadora, backend web, base de datos y hardware embebido** en una sola solución.

---

## Características

- Lectura de códigos QR en tiempo real con la webcam (OpenCV + pyzbar)
- Validación contra una base de datos de estudiantes inscritos: un QR desconocido se rechaza
- Registro automático de fecha y hora de cada asistencia
- Bloqueo de asistencias duplicadas: un estudiante solo puede registrarse una vez por día
- Confirmación física con ESP32-S3: LED verde y tono agudo si es válido, LED rojo y alarma grave si es inválido o duplicado
- Panel web para agregar, editar, eliminar y buscar estudiantes (filtro por grado y carrera, buscador en vivo)
- Registros de asistencia filtrables por fecha, grado y carrera
- Reportes en Excel (`.xlsx`) que respetan los filtros activos
- Inicio de todo el sistema con un doble clic (`iniciar_sistema.bat`)

---

## Arquitectura

```
   [Webcam]                [ESP32-S3]
      |                    (LED verde, LED rojo, buzzer)
      | video                    ^
      v                          | Serial USB (115200 baudios)
 [leer_qr.py] ---HTTP POST--> [app.py / Flask] <---> [asistencia.db (SQLite)]
  (OpenCV +                  (servidor web)              |
   pyzbar)                        |                       |
                                  v                       v
                         [Navegador web]           [Reportes Excel]
                       (HTML / Jinja2)               (openpyxl)
```

El ESP32-S3 **no es un servidor**: solo recibe una señal simple por USB (`1` válido, `0` inválido o duplicado). Toda la lógica vive en Flask, lo que mantiene el sistema simple y fácil de mantener.

### ¿Por qué el QR solo contiene la clave del estudiante?

Así los datos (nombre, grado, carrera) se pueden editar en la base de datos sin reimprimir ningún QR. El código funciona como un carné: solo identifica, y el sistema consulta el resto.

---

## Hardware

| Componente | Conexión |
|---|---|
| ESP32-S3 | USB a la PC (puerto COM, 115200 baudios) |
| LED verde | GPIO4 con resistencia de 220–330 Ω a GND |
| LED rojo | GPIO6 con resistencia de 220–330 Ω a GND |
| Buzzer pasivo | GPIO15 a GND |
| Webcam | Integrada o USB |

> En la placa usada, GPIO5 provocó reinicios en bucle al configurarlo como salida; por eso el buzzer va en GPIO15.

---

## Instalación

1. Clona el repositorio

   ```bash
   git clone https://github.com/Abner-Cal/assistcode-qr-attendance
   ```

2. Instala las dependencias

   ```bash
   pip install -r requirements.txt
   ```

3. Crea la base de datos y carga los estudiantes de ejemplo

   ```bash
   python init_db.py
   ```

4. Sube `esp32/asistencia_esp32.ino` a tu ESP32-S3 con Arduino IDE (placa: *ESP32S3 Dev Module*).

5. En `app.py`, ajusta el puerto de tu ESP32-S3:

   ```python
   PUERTO_ESP32 = "COM4"
   ```

   Si el ESP32-S3 no está conectado, el sistema funciona igual, solo sin confirmación física.

---

## Uso

**Opción rápida (Windows):** doble clic en `iniciar_sistema.bat`. Arranca el servidor, abre el navegador y activa la cámara.

**Opción manual**, en dos terminales:

```bash
python app.py
python leer_qr.py
```

Luego abre `http://127.0.0.1:5000/registros`.

Para generar el QR de un estudiante, crea un código que contenga **únicamente su clave** (por ejemplo `1`), igual a la clave registrada en la tabla de estudiantes.

### Páginas del sistema

| Ruta | Descripción |
|---|---|
| `/registros` | Asistencias con filtros por fecha, grado y carrera, y descarga en Excel |
| `/admin/estudiantes` | Alta, edición, eliminación y búsqueda de estudiantes |

---

## Estructura del proyecto

```
.
├── app.py                    # Servidor Flask (lógica principal)
├── init_db.py                # Crea la base de datos y carga estudiantes
├── leer_qr.py                # Lee QR desde la cámara y los envía al servidor
├── ver_datos.py              # Consulta rápida de la base de datos por consola
├── limpiar_asistencias.py    # Limpieza de asistencias por consola
├── listar_camaras.py         # Lista las cámaras disponibles
├── iniciar_sistema.bat       # Inicio del sistema con un doble clic
├── estudiantes.csv           # Estudiantes de ejemplo (datos ficticios)
├── requirements.txt
├── esp32/
│   └── asistencia_esp32.ino  # Código del ESP32-S3
└── templates/                # Páginas HTML (Jinja2)
```

---

## Hoja de ruta

- [ ] Versión con MySQL y hosting para uso institucional 24/7
- [ ] Uso de la cámara del celular como lector
- [ ] Autenticación para el panel de administración

---

## Autor

Proyecto desarrollado como trabajo de electrónica de bachillerato.
