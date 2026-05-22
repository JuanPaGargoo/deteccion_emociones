"""Widget que muestra el frame de la camara con overlays suaves (bbox redondeado)."""
import cv2
import numpy as np
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QImage, QPainter, QPen, QColor, QFont, QBrush, QPixmap
from PyQt6.QtWidgets import QWidget, QSizePolicy

from . import paleta as P


class VistaVideo(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.frame_rgb = None  # np.ndarray HxWx3 RGB
        self.rostro = None      # objeto Rostro
        self.etiqueta = None
        self.prob = 0.0
        self.color_emocion = P.TEAL
        self.setMinimumSize(640, 480)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setStyleSheet(f"background-color: {P.BG_PANEL}; border-radius: 14px;")

    def set_frame(self, frame_bgr, rostro=None, etiqueta=None, prob=0.0):
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        self.frame_rgb = rgb
        self.rostro = rostro
        self.etiqueta = etiqueta
        self.prob = prob
        self.color_emocion = P.COLOR_EMOCION.get(etiqueta, P.TEAL)
        self.update()

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        w_dst, h_dst = self.width(), self.height()
        painter.setBrush(QColor(P.BG_PANEL))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(0, 0, w_dst, h_dst, 14, 14)

        if self.frame_rgb is None:
            painter.setPen(QColor(P.TEXT_MUTED))
            painter.setFont(QFont("Segoe UI", 14))
            painter.drawText(
                QRectF(0, 0, w_dst, h_dst),
                Qt.AlignmentFlag.AlignCenter,
                "Iniciando camara..."
            )
            return

        # Convertir frame a QImage y escalar manteniendo aspect ratio
        h_src, w_src = self.frame_rgb.shape[:2]
        # Espejo horizontal (mas natural para webcam)
        img = np.ascontiguousarray(self.frame_rgb[:, ::-1, :])
        q_img = QImage(img.data, w_src, h_src, w_src * 3, QImage.Format.Format_RGB888)
        pix = QPixmap.fromImage(q_img)

        # Escala con letterboxing (mantiene proporcion)
        escala = min(w_dst / w_src, h_dst / h_src)
        w_esc = int(w_src * escala)
        h_esc = int(h_src * escala)
        x_off = (w_dst - w_esc) // 2
        y_off = (h_dst - h_esc) // 2
        painter.setClipPath(self._roundedPath(0, 0, w_dst, h_dst, 14))
        painter.drawPixmap(x_off, y_off, w_esc, h_esc, pix)

        # Dibujar bbox suave del rostro
        if self.rostro is not None:
            # bbox viene en coords del frame original; aplicar espejo horizontal
            rx = w_src - self.rostro.x - self.rostro.w  # por el flip
            ry = self.rostro.y
            rw = self.rostro.w
            rh = self.rostro.h
            x1 = x_off + int(rx * escala)
            y1 = y_off + int(ry * escala)
            x2 = x_off + int((rx + rw) * escala)
            y2 = y_off + int((ry + rh) * escala)

            color = QColor(self.color_emocion)
            pen = QPen(color, 3)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(QRectF(x1, y1, x2 - x1, y2 - y1), 12, 12)

            # Esquinas marcadas
            largo = 18
            pen2 = QPen(color, 5, cap=Qt.PenCapStyle.RoundCap)
            painter.setPen(pen2)
            painter.drawLine(x1, y1, x1 + largo, y1)
            painter.drawLine(x1, y1, x1, y1 + largo)
            painter.drawLine(x2, y1, x2 - largo, y1)
            painter.drawLine(x2, y1, x2, y1 + largo)
            painter.drawLine(x1, y2, x1 + largo, y2)
            painter.drawLine(x1, y2, x1, y2 - largo)
            painter.drawLine(x2, y2, x2 - largo, y2)
            painter.drawLine(x2, y2, x2, y2 - largo)

            # Etiqueta arriba del bbox
            if self.etiqueta:
                texto = f"{self.etiqueta}  {self.prob * 100:.1f}%"
                font = QFont("Segoe UI", 11, QFont.Weight.Bold)
                painter.setFont(font)
                fm = painter.fontMetrics()
                pad_x, pad_y = 10, 6
                tw = fm.horizontalAdvance(texto) + 2 * pad_x
                th = fm.height() + 2 * pad_y
                tx = x1
                ty = max(y_off + 4, y1 - th - 6)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(color)
                painter.drawRoundedRect(QRectF(tx, ty, tw, th), 8, 8)
                painter.setPen(QColor(P.BG_DARK))
                painter.drawText(
                    QRectF(tx, ty, tw, th),
                    Qt.AlignmentFlag.AlignCenter,
                    texto
                )

    def _roundedPath(self, x, y, w, h, r):
        from PyQt6.QtGui import QPainterPath
        p = QPainterPath()
        p.addRoundedRect(QRectF(x, y, w, h), r, r)
        return p
