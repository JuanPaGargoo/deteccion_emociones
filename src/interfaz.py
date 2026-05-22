"""Modulo 5: Interfaz visual (OpenCV) que muestra video, bbox y probabilidades."""
import cv2

from src.modelo import EMOCIONES

COLOR_BOX = (59, 212, 174)       # teal
COLOR_TEXTO = (255, 255, 255)
COLOR_BARRA = (122, 139, 167)
COLOR_BARRA_TOP = (96, 165, 250)
FUENTE = cv2.FONT_HERSHEY_SIMPLEX


def dibujar_rostro(frame, rostro, etiqueta, prob):
    x, y, w, h = rostro.x, rostro.y, rostro.w, rostro.h
    cv2.rectangle(frame, (x, y), (x + w, y + h), COLOR_BOX, 2)
    texto = f"{etiqueta}  {prob*100:.1f}%"
    (tw, th), _ = cv2.getTextSize(texto, FUENTE, 0.7, 2)
    cv2.rectangle(frame, (x, y - th - 10), (x + tw + 10, y), COLOR_BOX, -1)
    cv2.putText(frame, texto, (x + 5, y - 6), FUENTE, 0.7, (0, 0, 0), 2)


def dibujar_panel(frame, probs, fps):
    h, w = frame.shape[:2]
    panel_w = 260
    overlay = frame.copy()
    cv2.rectangle(overlay, (w - panel_w, 0), (w, h), (26, 31, 46), -1)
    cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)

    cv2.putText(frame, "Probabilidades", (w - panel_w + 12, 26),
                FUENTE, 0.6, COLOR_BOX, 2)
    cv2.putText(frame, f"FPS: {fps:.1f}", (w - panel_w + 12, h - 14),
                FUENTE, 0.55, COLOR_TEXTO, 1)

    if probs is None:
        cv2.putText(frame, "Sin rostro detectado",
                    (w - panel_w + 12, 60), FUENTE, 0.5, COLOR_TEXTO, 1)
        return

    top = int(max(range(len(probs)), key=lambda i: probs[i]))
    barra_x = w - panel_w + 12
    barra_w_max = panel_w - 24
    y0 = 50
    for i, p in enumerate(probs):
        nombre = EMOCIONES[i]
        cv2.putText(frame, nombre, (barra_x, y0 + i * 30),
                    FUENTE, 0.45, COLOR_TEXTO, 1)
        cv2.rectangle(frame,
                      (barra_x, y0 + i * 30 + 6),
                      (barra_x + barra_w_max, y0 + i * 30 + 18),
                      (42, 49, 66), -1)
        color = COLOR_BARRA_TOP if i == top else COLOR_BARRA
        cv2.rectangle(frame,
                      (barra_x, y0 + i * 30 + 6),
                      (barra_x + int(barra_w_max * float(p)), y0 + i * 30 + 18),
                      color, -1)
        cv2.putText(frame, f"{p*100:4.1f}%",
                    (barra_x + barra_w_max - 55, y0 + i * 30 + 17),
                    FUENTE, 0.4, COLOR_TEXTO, 1)


def mostrar(frame, titulo="Deteccion de emociones - ITM"):
    cv2.imshow(titulo, frame)
    return cv2.waitKey(1) & 0xFF


def cerrar():
    cv2.destroyAllWindows()
