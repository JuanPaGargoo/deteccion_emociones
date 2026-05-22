"""Widgets personalizados: barra de probabilidad animada, card de emocion, KPI."""
from PyQt6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve, pyqtProperty, QRectF
)
from PyQt6.QtGui import QPainter, QColor, QBrush, QFont, QPen
from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QVBoxLayout, QHBoxLayout, QSizePolicy
)

from . import paleta as P


class BarraProbabilidad(QWidget):
    """Barra horizontal animada para una emocion."""

    def __init__(self, nombre, color_hex, parent=None):
        super().__init__(parent)
        self.nombre = nombre
        self.color = QColor(color_hex)
        self._valor = 0.0     # objetivo (0..1)
        self._mostrado = 0.0  # animado (0..1)
        self._es_top = False
        self.setMinimumHeight(38)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

        self._anim = QPropertyAnimation(self, b"mostrado")
        self._anim.setDuration(220)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def actualizar(self, valor, es_top=False):
        self._valor = max(0.0, min(1.0, float(valor)))
        self._es_top = es_top
        self._anim.stop()
        self._anim.setStartValue(self._mostrado)
        self._anim.setEndValue(self._valor)
        self._anim.start()

    def get_mostrado(self):
        return self._mostrado

    def set_mostrado(self, v):
        self._mostrado = v
        self.update()

    mostrado = pyqtProperty(float, get_mostrado, set_mostrado)

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        # Nombre arriba
        painter.setPen(QColor(P.TEXT_PRIMARY))
        font = QFont("Segoe UI", 9, QFont.Weight.DemiBold)
        painter.setFont(font)
        painter.drawText(QRectF(0, 2, w, 16), Qt.AlignmentFlag.AlignLeft, self.nombre)

        # Porcentaje a la derecha
        painter.setPen(QColor(P.TEXT_SECONDARY))
        porc = f"{self._mostrado * 100:5.1f}%"
        painter.drawText(QRectF(0, 2, w, 16), Qt.AlignmentFlag.AlignRight, porc)

        # Fondo de la barra
        barra_y = 22
        barra_h = 10
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(P.BG_PANEL_LIGHT))
        painter.drawRoundedRect(QRectF(0, barra_y, w, barra_h), 5, 5)

        # Barra rellena
        if self._mostrado > 0.001:
            color = QColor(self.color)
            if not self._es_top:
                color.setAlpha(160)
            painter.setBrush(color)
            ancho = max(2, int(w * self._mostrado))
            painter.drawRoundedRect(QRectF(0, barra_y, ancho, barra_h), 5, 5)


class CardEmocionDominante(QFrame):
    """Card grande con icono + nombre + probabilidad."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setMinimumHeight(180)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(4)

        self.lbl_seccion = QLabel("EMOCION DETECTADA")
        self.lbl_seccion.setObjectName("seccion")
        lay.addWidget(self.lbl_seccion)

        h = QHBoxLayout()
        h.setSpacing(16)

        self.lbl_icono = QLabel("\U0001F636")
        self.lbl_icono.setObjectName("emocionIcono")
        self.lbl_icono.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_icono.setMinimumWidth(80)
        h.addWidget(self.lbl_icono)

        v = QVBoxLayout()
        v.setSpacing(2)
        self.lbl_emocion = QLabel("Esperando...")
        self.lbl_emocion.setObjectName("emocionGrande")
        self.lbl_prob = QLabel("--")
        self.lbl_prob.setObjectName("emocionProb")
        v.addWidget(self.lbl_emocion)
        v.addWidget(self.lbl_prob)
        v.addStretch()
        h.addLayout(v)
        h.addStretch()

        lay.addLayout(h)
        lay.addStretch()

    def actualizar(self, etiqueta, prob):
        color = P.COLOR_EMOCION.get(etiqueta, P.TEAL)
        icono = P.ICONO_EMOCION.get(etiqueta, "\U0001F636")
        self.lbl_emocion.setText(etiqueta)
        self.lbl_emocion.setStyleSheet(f"color: {color}; font-size: 42px; font-weight: 800;")
        self.lbl_prob.setText(f"Confianza: {prob * 100:.1f}%")
        self.lbl_icono.setText(icono)

    def limpiar(self):
        self.lbl_emocion.setText("Sin rostro")
        self.lbl_emocion.setStyleSheet(f"color: {P.TEXT_MUTED}; font-size: 42px; font-weight: 800;")
        self.lbl_prob.setText("--")
        self.lbl_icono.setText("\U0001F636")


class KPI(QFrame):
    """Tarjeta pequena para un indicador numerico."""

    def __init__(self, label, color_hex=P.TEAL, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.color = color_hex
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(2)

        self.lbl_valor = QLabel("--")
        self.lbl_valor.setObjectName("kpiValor")
        self.lbl_valor.setStyleSheet(f"color: {color_hex}; font-size: 26px; font-weight: 800;")
        self.lbl_label = QLabel(label.upper())
        self.lbl_label.setObjectName("kpiLabel")

        lay.addWidget(self.lbl_valor)
        lay.addWidget(self.lbl_label)

    def set_valor(self, texto):
        self.lbl_valor.setText(str(texto))
