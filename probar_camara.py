"""Prueba rapida: abre camara + MediaPipe y dibuja bounding box.
No requiere modelo entrenado. Sirve para validar el setup antes de Colab.

Uso:
    python probar_camara.py

Salir: Q o ESC.
"""
import time

from src.captura import Camara
from src.deteccion_facial import DetectorFacial
from src import interfaz


def main():
    detector = DetectorFacial(confianza_min=0.5)
    print("Abriendo camara... (Q o ESC para salir)")

    t_anterior = time.time()
    fps = 0.0

    with Camara() as cam:
        try:
            while True:
                frame = cam.leer()
                if frame is None:
                    break

                t = time.time()
                dt = t - t_anterior
                if dt > 0:
                    fps = 0.9 * fps + 0.1 * (1.0 / dt)
                t_anterior = t

                rostros = detector.detectar(frame)
                for r in rostros:
                    interfaz.dibujar_rostro(frame, r, "Prueba", r.score)

                interfaz.dibujar_panel(frame, None, fps)
                tecla = interfaz.mostrar(frame, "Prueba camara + MediaPipe")
                if tecla in (ord("q"), ord("Q"), 27):
                    break
        finally:
            interfaz.cerrar()
            detector.cerrar()

    print("Prueba terminada correctamente.")


if __name__ == "__main__":
    main()
