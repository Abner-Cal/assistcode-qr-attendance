from flask import Flask, request, jsonify, render_template, redirect, url_for, send_file
import sqlite3
from datetime import datetime
import serial
import io
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

app = Flask(__name__)


PUERTO_ESP32 = "COM4"  
BAUDIOS = 115200

try:
    esp32 = serial.Serial(PUERTO_ESP32, BAUDIOS, timeout=1)
    print(f"Conectado al ESP32-S3 en {PUERTO_ESP32}")
except serial.SerialException:
    esp32 = None
    print(f"No se pudo conectar al ESP32-S3 en {PUERTO_ESP32}. Continuando sin confirmación física.")


def notificar_esp32(valido: bool):
    if esp32 is None:
        return
    try:
        mensaje = "1\n" if valido else "0\n"
        esp32.write(mensaje.encode("utf-8"))
    except serial.SerialException:
        print("Error al enviar datos al ESP32-S3.")


def conectar():
    conexion = sqlite3.connect("asistencia.db")
    conexion.row_factory = sqlite3.Row
    return conexion


def obtener_asistencias(fecha=None, grado=None, carrera=None):
    conexion = conectar()
    cursor = conexion.cursor()

    consulta = """
        SELECT asistencias.id, asistencias.clave, estudiantes.nombre, estudiantes.apellido,
               estudiantes.grado, estudiantes.carrera, asistencias.fecha_hora
        FROM asistencias
        JOIN estudiantes ON asistencias.clave = estudiantes.clave
        WHERE 1=1
    """
    parametros = []

    if fecha:
        consulta += " AND asistencias.fecha_hora LIKE ?"
        parametros.append(f"{fecha}%")

    if grado:
        consulta += " AND estudiantes.grado = ?"
        parametros.append(grado)

    if carrera:
        consulta += " AND estudiantes.carrera = ?"
        parametros.append(carrera)

    consulta += " ORDER BY asistencias.fecha_hora DESC"

    cursor.execute(consulta, parametros)
    asistencias = cursor.fetchall()
    conexion.close()
    return asistencias


def obtener_grados_y_carreras():
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("SELECT DISTINCT grado FROM estudiantes ORDER BY grado")
    grados = [fila["grado"] for fila in cursor.fetchall()]
    cursor.execute("SELECT DISTINCT carrera FROM estudiantes WHERE carrera IS NOT NULL AND carrera != '' ORDER BY carrera")
    carreras = [fila["carrera"] for fila in cursor.fetchall()]
    conexion.close()
    return grados, carreras


@app.route("/registrar", methods=["POST"])
def registrar():
    datos = request.get_json()
    clave = datos.get("clave", "").strip()

    if not clave:
        return jsonify({"estado": "error", "mensaje": "No se recibió una clave"}), 400

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM estudiantes WHERE clave = ?", (clave,))
    estudiante = cursor.fetchone()

    if estudiante is None:
        conexion.close()
        notificar_esp32(valido=False)
        return jsonify({"estado": "invalido", "mensaje": "QR invalido / estudiante no inscrito"}), 404

    hoy = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("""
        SELECT * FROM asistencias
        WHERE clave = ? AND fecha_hora LIKE ?
    """, (clave, f"{hoy}%"))
    ya_registrado = cursor.fetchone()

    if ya_registrado is not None:
        conexion.close()
        notificar_esp32(valido=False)
        return jsonify({
            "estado": "duplicado",
            "mensaje": "Este estudiante ya registro asistencia hoy",
            "nombre": estudiante["nombre"],
            "apellido": estudiante["apellido"]
        }), 409

    fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO asistencias (clave, fecha_hora) VALUES (?, ?)", (clave, fecha_hora))
    conexion.commit()
    conexion.close()

    notificar_esp32(valido=True)

    return jsonify({
        "estado": "ok",
        "mensaje": "Asistencia registrada",
        "nombre": estudiante["nombre"],
        "apellido": estudiante["apellido"],
        "grado": estudiante["grado"],
        "carrera": estudiante["carrera"],
        "fecha_hora": fecha_hora
    })


@app.route("/registros")
def ver_registros():
    fecha_filtro = request.args.get("fecha", "")
    grado_filtro = request.args.get("grado", "")
    carrera_filtro = request.args.get("carrera", "")

    asistencias = obtener_asistencias(
        fecha_filtro if fecha_filtro else None,
        grado_filtro if grado_filtro else None,
        carrera_filtro if carrera_filtro else None
    )
    grados_disponibles, carreras_disponibles = obtener_grados_y_carreras()

    return render_template(
        "registros.html",
        asistencias=asistencias,
        fecha_filtro=fecha_filtro,
        grado_filtro=grado_filtro,
        carrera_filtro=carrera_filtro,
        grados_disponibles=grados_disponibles,
        carreras_disponibles=carreras_disponibles,
        mensaje=request.args.get("mensaje"),
        error=request.args.get("error")
    )


@app.route("/admin/asistencias/exportar")
def exportar_excel():
    fecha_filtro = request.args.get("fecha", "")
    grado_filtro = request.args.get("grado", "")
    carrera_filtro = request.args.get("carrera", "")

    asistencias = obtener_asistencias(
        fecha_filtro if fecha_filtro else None,
        grado_filtro if grado_filtro else None,
        carrera_filtro if carrera_filtro else None
    )

    libro = Workbook()
    hoja = libro.active
    hoja.title = "Asistencias"

    encabezados = ["ID", "Nombre", "Apellido", "Grado", "Carrera", "Fecha y Hora"]
    hoja.append(encabezados)

    for celda in hoja[1]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill(start_color="0A0F2C", end_color="0A0F2C", fill_type="solid")

    for registro in asistencias:
        hoja.append([
            registro["clave"],
            registro["nombre"],
            registro["apellido"],
            registro["grado"],
            registro["carrera"],
            registro["fecha_hora"]
        ])

    for columna in hoja.columns:
        ancho_max = max(len(str(celda.value)) if celda.value else 0 for celda in columna)
        hoja.column_dimensions[columna[0].column_letter].width = ancho_max + 4

    archivo_memoria = io.BytesIO()
    libro.save(archivo_memoria)
    archivo_memoria.seek(0)

    partes_nombre = ["asistencias"]
    if fecha_filtro:
        partes_nombre.append(fecha_filtro)
    if grado_filtro:
        partes_nombre.append(grado_filtro.replace(" ", "_"))
    if carrera_filtro:
        partes_nombre.append(carrera_filtro.replace(" ", "_"))
    if len(partes_nombre) == 1:
        partes_nombre.append("todas")

    nombre_archivo = "_".join(partes_nombre) + ".xlsx"

    return send_file(
        archivo_memoria,
        as_attachment=True,
        download_name=nombre_archivo,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@app.route("/admin/asistencias/eliminar/<int:id_asistencia>", methods=["POST"])
def eliminar_asistencia(id_asistencia):
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM asistencias WHERE id = ?", (id_asistencia,))
    conexion.commit()
    conexion.close()
    return redirect(url_for("ver_registros", mensaje="Registro eliminado."))


@app.route("/admin/asistencias/eliminar_hoy", methods=["POST"])
def eliminar_asistencias_hoy():
    hoy = datetime.now().strftime("%Y-%m-%d")
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM asistencias WHERE fecha_hora LIKE ?", (f"{hoy}%",))
    conexion.commit()
    conexion.close()
    return redirect(url_for("ver_registros", mensaje=f"Se eliminaron los registros del día {hoy}."))


@app.route("/admin/asistencias/eliminar_todas", methods=["POST"])
def eliminar_todas_asistencias():
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM asistencias")
    conexion.commit()
    conexion.close()
    return redirect(url_for("ver_registros", mensaje="Se eliminaron todos los registros de asistencia."))




@app.route("/admin/estudiantes")
def admin_estudiantes():
    filtro_grado = request.args.get("grado", "")
    filtro_carrera = request.args.get("carrera", "")

    conexion = conectar()
    cursor = conexion.cursor()

    consulta = "SELECT * FROM estudiantes WHERE 1=1"
    parametros = []

    if filtro_grado:
        consulta += " AND grado = ?"
        parametros.append(filtro_grado)

    if filtro_carrera:
        consulta += " AND carrera = ?"
        parametros.append(filtro_carrera)

    consulta += " ORDER BY grado, apellido, nombre"

    cursor.execute(consulta, parametros)
    estudiantes = cursor.fetchall()

    grados_disponibles, carreras_disponibles = obtener_grados_y_carreras()

    conexion.close()

    return render_template(
        "admin_estudiantes.html",
        estudiantes=estudiantes,
        grados_disponibles=grados_disponibles,
        carreras_disponibles=carreras_disponibles,
        filtro_grado=filtro_grado,
        filtro_carrera=filtro_carrera,
        mensaje=request.args.get("mensaje"),
        error=request.args.get("error")
    )


@app.route("/admin/estudiantes/nuevo", methods=["POST"])
def admin_agregar_estudiante():
    clave = request.form.get("clave", "").strip()
    nombre = request.form.get("nombre", "").strip()
    apellido = request.form.get("apellido", "").strip()
    grado = request.form.get("grado", "").strip()
    carrera = request.form.get("carrera", "").strip()

    conexion = conectar()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "INSERT INTO estudiantes (clave, nombre, apellido, grado, carrera) VALUES (?, ?, ?, ?, ?)",
            (clave, nombre, apellido, grado, carrera)
        )
        conexion.commit()
        mensaje = f"Estudiante {nombre} {apellido} agregado correctamente."
        error = ""
    except sqlite3.IntegrityError:
        mensaje = f"Ya existe un estudiante con el ID {clave}."
        error = "1"
    finally:
        conexion.close()

    return redirect(url_for("admin_estudiantes", mensaje=mensaje, error=error))


@app.route("/admin/estudiantes/editar/<clave>", methods=["GET", "POST"])
def admin_editar_estudiante(clave):
    conexion = conectar()
    cursor = conexion.cursor()

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        grado = request.form.get("grado", "").strip()
        carrera = request.form.get("carrera", "").strip()

        cursor.execute(
            "UPDATE estudiantes SET nombre = ?, apellido = ?, grado = ?, carrera = ? WHERE clave = ?",
            (nombre, apellido, grado, carrera, clave)
        )
        conexion.commit()
        conexion.close()
        return redirect(url_for("admin_estudiantes", mensaje=f"Estudiante {nombre} {apellido} actualizado."))

    cursor.execute("SELECT * FROM estudiantes WHERE clave = ?", (clave,))
    est = cursor.fetchone()
    conexion.close()

    if est is None:
        return redirect(url_for("admin_estudiantes", mensaje="Estudiante no encontrado.", error="1"))

    return render_template("admin_editar_estudiante.html", est=est)


@app.route("/admin/estudiantes/eliminar/<clave>", methods=["POST"])
def admin_eliminar_estudiante(clave):
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM estudiantes WHERE clave = ?", (clave,))
    est = cursor.fetchone()

    if est is not None:
        cursor.execute("DELETE FROM estudiantes WHERE clave = ?", (clave,))
        conexion.commit()
        mensaje = f"Estudiante {est['nombre']} {est['apellido']} eliminado."
    else:
        mensaje = "Estudiante no encontrado."

    conexion.close()
    return redirect(url_for("admin_estudiantes", mensaje=mensaje))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)