import cv2

print("Buscando cámaras disponibles...\n")

indice = 0
camaras_encontradas = 0

while indice < 5:  
    camara = cv2.VideoCapture(indice)

    if camara.isOpened():
        ok, cuadro = camara.read()
        if ok:
            print(f"Cámara encontrada en índice: {indice}")
            camaras_encontradas += 1
        camara.release()

    indice += 1

if camaras_encontradas == 0:
    print("No se encontró ninguna cámara.")
else:
    print(f"\nTotal de cámaras detectadas: {camaras_encontradas}")