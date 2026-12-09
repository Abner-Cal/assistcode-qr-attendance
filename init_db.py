import sqlite3
import csv

conexion = sqlite3.connect("asistencia.db")
cursor = conexion.cursor()


cursor.execute("""
CREATE TABLE IF NOT EXISTS estudiantes (
    clave TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    apellido TEXT NOT NULL,
    grado TEXT NOT NULL,
    carrera TEXT
)
""")


cursor.execute("""
CREATE TABLE IF NOT EXISTS asistencias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    clave TEXT NOT NULL,
    fecha_hora TEXT NOT NULL,
    FOREIGN KEY (clave) REFERENCES estudiantes(clave)
)
""")


with open("estudiantes.csv", newline="", encoding="utf-8") as archivo:
    lector = csv.DictReader(archivo)
    for fila in lector:
        cursor.execute("""
        INSERT OR REPLACE INTO estudiantes (clave, nombre, apellido, grado, carrera)
        VALUES (?, ?, ?, ?, ?)
        """, (fila["clave"], fila["nombre"], fila["apellido"], fila["grado"], fila["carrera"]))

conexion.commit()
conexion.close()
print("Base de datos creada y estudiantes cargados correctamente.")