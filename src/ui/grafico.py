"""Mini grafico temporal de las 7 emociones (ultimos N segundos)."""
from collections import deque
import numpy as np
import pyqtgraph as pg
from PyQt6.QtGui import QColor

from . import paleta as P


class GraficoTemporal(pg.PlotWidget):
    """Grafico de lineas que muestra la probabilidad de cada emocion en el tiempo."""

    def __init__(self, etiquetas, ventana_seg=30, parent=None):
        super().__init__(parent)
        self.etiquetas = etiquetas
        self.ventana = ventana_seg

        pg.setConfigOptions(antialias=True)
        self.setBackground(QColor(P.BG_CARD))
        self.showGrid(x=False, y=True, alpha=0.15)
        self.setMouseEnabled(x=False, y=False)
        self.setMenuEnabled(False)
        self.hideButtons()
        self.setYRange(0, 1, padding=0.02)
        self.setXRange(-ventana_seg, 0, padding=0)

        eje_x = self.getAxis("bottom")
        eje_y = self.getAxis("left")
        for eje in (eje_x, eje_y):
            eje.setPen(QColor(P.BORDER))
            eje.setTextPen(QColor(P.TEXT_MUTED))

        eje_x.setLabel("Segundos", color=P.TEXT_MUTED, size="9pt")
        eje_y.setTicks([[(0, "0"), (0.5, "0.5"), (1, "1")]])

        self.tiempos = deque(maxlen=600)
        self.series = {e: deque(maxlen=600) for e in etiquetas}
        self.curvas = {}
        for e in etiquetas:
            color = QColor(P.COLOR_EMOCION.get(e, P.TEAL))
            pen = pg.mkPen(color=color, width=2)
            self.curvas[e] = self.plot([], [], pen=pen, name=e)

        # Leyenda compacta
        leyenda = self.addLegend(offset=(8, 5), labelTextColor=P.TEXT_SECONDARY,
                                 labelTextSize="8pt", brush=QColor(P.BG_PANEL),
                                 pen=QColor(P.BORDER))
        for nombre, curva in self.curvas.items():
            leyenda.addItem(curva, nombre)

    def push(self, t_seg, probs):
        self.tiempos.append(t_seg)
        for i, e in enumerate(self.etiquetas):
            self.series[e].append(float(probs[i]))
        self._redibujar(t_seg)

    def push_vacio(self, t_seg):
        self.tiempos.append(t_seg)
        for e in self.etiquetas:
            self.series[e].append(0.0)
        self._redibujar(t_seg)

    def _redibujar(self, t_actual):
        if not self.tiempos:
            return
        xs = np.array(self.tiempos) - t_actual
        for e in self.etiquetas:
            self.curvas[e].setData(xs, np.array(self.series[e]))
