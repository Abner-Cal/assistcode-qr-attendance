import sqlite3

conexion = sqlite3.connect("asistencia.db")
cursor = conexion.cursor()

print("=== ESTUDIANTES INSCRITOS ===")
cursor.execute("SELECT * FROM estudiantes")
estudiantes = cursor.fetchall()
print(f"Total: {len(estudiantes)}\n")
for fila in estudiantes:
    print(fila)

print("\n=== ASISTENCIAS REGISTRADAS ===")
cursor.execute("""
SELECT asistencias.id, estudiantes.clave, estudiantes.nombre, estudiantes.apellido,
       estudiantes.grado, estudiantes.carrera, asistencias.fecha_hora
FROM asistencias
JOIN estudiantes ON asistencias.clave = estudiantes.clave
ORDER BY asistencias.fecha_hora DESC
""")
asistencias = cursor.fetchall()
print(f"Total: {len(asistencias)}\n")
for fila in asistencias:
    print(fila)

conexion.close()