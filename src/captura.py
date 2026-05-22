"""Modulo 1: Captura de video desde camara web (OpenCV)."""
import cv2


class Camara:
    def __init__(self, indice=0, ancho=1280, alto=720, fps=30):
        self.indice = indice
        self.ancho = ancho
        self.alto = alto
        self.fps = fps
        self.cap = None

    def abrir(self):
        backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]
        for backend in backends:
            cap = cv2.VideoCapture(self.indice, backend)
            if cap.isOpened():
                self.cap = cap
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.ancho)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.alto)
                self.cap.set(cv2.CAP_PROP_FPS, self.fps)
                return self
            cap.release()
        raise RuntimeError(
            f"No se pudo abrir la camara {self.indice}. "
            "Verifica que ningun otro programa la este usando."
        )

    def leer(self):
        if self.cap is None:
            raise RuntimeError("La camara no esta abierta. Llama a abrir() primero.")
        ok, frame = self.cap.read()
        if not ok:
            return None
        return frame

    def cerrar(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    def __enter__(self):
        return self.abrir()

    def __exit__(self, exc_type, exc, tb):
        self.cerrar()
