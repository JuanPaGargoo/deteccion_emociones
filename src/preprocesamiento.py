"""Modulo 3: Preprocesamiento del ROI facial para FER-2013 (48x48 gris)."""
import cv2
import numpy as np


TAMANO = 48


def recortar_rostro(frame_bgr, rostro, margen=0.15):
    h, w = frame_bgr.shape[:2]
    mx = int(rostro.w * margen)
    my = int(rostro.h * margen)
    x1 = max(0, rostro.x - mx)
    y1 = max(0, rostro.y - my)
    x2 = min(w, rostro.x + rostro.w + mx)
    y2 = min(h, rostro.y + rostro.h + my)
    return frame_bgr[y1:y2, x1:x2]


def preprocesar(roi_bgr):
    """Devuelve un tensor (1, 48, 48, 1) listo para el modelo."""
    if roi_bgr is None or roi_bgr.size == 0:
        return None
    gris = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2GRAY)
    gris = cv2.equalizeHist(gris)
    redim = cv2.resize(gris, (TAMANO, TAMANO), interpolation=cv2.INTER_AREA)
    norm = redim.astype(np.float32) / 255.0
    return norm.reshape(1, TAMANO, TAMANO, 1)
