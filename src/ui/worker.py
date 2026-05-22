"""Hilo de procesamiento: captura camara + detecta + clasifica.
Emite senales al hilo principal para que la UI las pinte.
"""
import time
import numpy as np
from PyQt6.QtCore import QThread, pyqtSignal

from src.captura import Camara
from src.deteccion_facial import DetectorFacial
from src.preprocesamiento import preprocesar, recortar_rostro
from src.modelo import ClasificadorEmociones, EMOCIONES


class WorkerEmociones(QThread):
    """Corre en bucle: lee frame -> detecta -> predice -> emite resultado."""

    frame_listo = pyqtSignal(object, object, object, float, float, float)
    # (frame_bgr, rostro|None, probs|None, fps, latencia_ms, t_seg)

    error = pyqtSignal(str)

    def __init__(self, ruta_modelo, indice_camara=0, registrador=None, parent=None):
        super().__init__(parent)
        self.ruta_modelo = ruta_modelo
        self.indice_camara = indice_camara
        self.registrador = registrador  # opcional: instancia de RegistradorSesion
        self._corriendo = True
        self._pausado = False

    def pausar(self, pausado):
        self._pausado = pausado

    def detener(self):
        self._corriendo = False

    def run(self):
        try:
            clasificador = ClasificadorEmociones(self.ruta_modelo)
            detector = DetectorFacial(confianza_min=0.5)
        except Exception as e:
            self.error.emit(f"Error inicializando modelo o detector: {e}")
            return

        try:
            cam = Camara(indice=self.indice_camara).abrir()
        except Exception as e:
            self.error.emit(f"No se pudo abrir la camara: {e}")
            detector.cerrar()
            return

        t_inicio = time.time()
        t_prev = t_inicio
        fps = 0.0

        try:
            while self._corriendo:
                if self._pausado:
                    time.sleep(0.05)
                    continue

                frame = cam.leer()
                if frame is None:
                    time.sleep(0.01)
                    continue

                t_ahora = time.time()
                dt = t_ahora - t_prev
                if dt > 0:
                    fps = 0.85 * fps + 0.15 * (1.0 / dt)
                t_prev = t_ahora

                t_inf_0 = time.time()
                rostros = detector.detectar(frame)
                rostro = rostros[0] if rostros else None
                probs = None

                if rostro is not None:
                    roi = recortar_rostro(frame, rostro)
                    x = preprocesar(roi)
                    if x is not None:
                        idx, etiqueta, probs = clasificador.predecir(x)
                        if self.registrador is not None:
                            self.registrador.registrar(etiqueta, float(probs[idx]), fps)
                latencia_ms = (time.time() - t_inf_0) * 1000

                self.frame_listo.emit(
                    frame, rostro, probs, fps, latencia_ms, t_ahora - t_inicio
                )
        finally:
            cam.cerrar()
            detector.cerrar()
            if self.registrador is not None:
                self.registrador.descargar()
