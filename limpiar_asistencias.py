import sqlite3
from datetime import datetime

conexion = sqlite3.connect("asistencia.db")
cursor = conexion.cursor()

print("¿Qué deseas borrar?")
print("1. Solo las asistencias de HOY")
print("2. TODAS las asistencias (de todos los días)")

opcion = input("Escribe 1 o 2: ").strip()

if opcion == "1":
    hoy = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("DELETE FROM asistencias WHERE fecha_hora LIKE ?", (f"{hoy}%",))
    print(f"Se borraron las asistencias del día {hoy}.")

elif opcion == "2":
    confirmacion = input("Esto borrará TODOS los registros. ¿Estás seguro? (si/no): ").strip().lower()
    if confirmacion == "si":
        cursor.execute("DELETE FROM asistencias")
        print("Se borraron todas las asistencias.")
    else:
        print("Operación cancelada.")

else:
    print("Opción no válida.")

conexion.commit()
conexion.close()