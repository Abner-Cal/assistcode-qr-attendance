import cv2
from pyzbar.pyzbar import decode
import requests

URL_SERVIDOR = "http://127.0.0.1:5000/registrar"

camara = cv2.VideoCapture(0)
ultimo_qr = ""

print("Cámara iniciada. Presiona 'q' para salir.")

while True:
    ok, cuadro = camara.read()
    if not ok:
        break

    codigos = decode(cuadro)
    for codigo in codigos:
        texto = codigo.data.decode("utf-8").strip()

        if texto != ultimo_qr:
            ultimo_qr = texto

            try:
                respuesta = requests.post(URL_SERVIDOR, json={"clave": texto})
                resultado = respuesta.json()

                if resultado["estado"] == "ok":
                    print(f"Asistencia registrada -> {resultado['nombre']} {resultado['apellido']} | {resultado['fecha_hora']}")
                elif resultado["estado"] == "duplicado":
                    print(f"Ya registrado hoy -> {resultado['nombre']} {resultado['apellido']}")
                else:
                    print(f"QR inválido: {texto} -> {resultado['mensaje']}")

            except requests.exceptions.ConnectionError:
                print("No se pudo conectar con el servidor. ¿Está corriendo app.py?")

    cv2.imshow("Lector de QR - presiona q para salir", cuadro)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camara.release()
cv2.destroyAllWindows()