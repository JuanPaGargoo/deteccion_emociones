"""Ventana principal del dashboard de deteccion de emociones."""
import os
import time
from datetime import datetime

import numpy as np
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QPixmap, QPainter
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton,
    QHBoxLayout, QVBoxLayout, QGridLayout, QSizePolicy, QFileDialog,
)

from src.modelo import EMOCIONES
from . import paleta as P
from .estilos import GLOBAL_QSS
from .video import VistaVideo
from .widgets import BarraProbabilidad, CardEmocionDominante, KPI
from .grafico import GraficoTemporal
from .worker import WorkerEmociones
from . import iconos


class VentanaPrincipal(QMainWindow):
    def __init__(self, ruta_modelo, indice_camara=0, con_db=False):
        super().__init__()
        self.setWindowTitle("Deteccion de Emociones · ITM")
        self.setStyleSheet(GLOBAL_QSS)
        self.resize(1480, 900)
        self.setMinimumSize(1200, 760)

        self.ruta_modelo = ruta_modelo
        self.indice_camara = indice_camara
        self.con_db = con_db
        self.codigo_sesion = None
        self.registrador = None
        self._pausado = False
        self._frame_actual = None

        # Inicializar registrador de BD si se pidio
        if con_db:
            from src.db import inicializar_schema, nuevo_codigo_anon, RegistradorSesion
            inicializar_schema()
            self.codigo_sesion = nuevo_codigo_anon()
            self.registrador = RegistradorSesion(self.codigo_sesion, tamano_lote=30)

        # Contadores acumulados
        self.total_frames = 0
        self.frames_con_rostro = 0
        self.conteo_emociones = {e: 0 for e in EMOCIONES}
        self.t_inicio_sesion = time.time()

        # Construir layout
        self._construir_ui()

        # Lanzar worker
        self.worker = WorkerEmociones(ruta_modelo, indice_camara, self.registrador)
        self.worker.frame_listo.connect(self._on_frame)
        self.worker.error.connect(self._on_error)
        self.worker.start()

        # Timer para actualizar duracion de sesion
        self.timer_sesion = QTimer(self)
        self.timer_sesion.timeout.connect(self._tick_sesion)
        self.timer_sesion.start(1000)

    # ---------- UI ----------
    def _construir_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        layout_main = QVBoxLayout(root)
        layout_main.setContentsMargins(0, 0, 0, 0)
        layout_main.setSpacing(0)

        layout_main.addWidget(self._crear_header())

        cuerpo = QWidget()
        layout_cuerpo = QHBoxLayout(cuerpo)
        layout_cuerpo.setContentsMargins(18, 14, 18, 14)
        layout_cuerpo.setSpacing(14)
        layout_main.addWidget(cuerpo, 1)

        # Columna izquierda (60%): video + grafico
        col_izq = QVBoxLayout()
        col_izq.setSpacing(14)

        self.vista_video = VistaVideo()
        col_izq.addWidget(self.vista_video, 3)

        # Mini KPIs bajo el video
        kpis_row = QHBoxLayout()
        kpis_row.setSpacing(12)
        self.kpi_fps = KPI("FPS", P.TEAL)
        self.kpi_latencia = KPI("Latencia inferencia", P.BLUE)
        self.kpi_deteccion = KPI("Tasa de deteccion", P.PURPLE)
        self.kpi_duracion = KPI("Duracion sesion", P.YELLOW)
        for k in (self.kpi_fps, self.kpi_latencia, self.kpi_deteccion, self.kpi_duracion):
            kpis_row.addWidget(k)
        col_izq.addLayout(kpis_row)

        # Grafico temporal
        graf_panel = QFrame()
        graf_panel.setObjectName("card")
        gl = QVBoxLayout(graf_panel)
        gl.setContentsMargins(16, 12, 16, 12)
        gl.setSpacing(4)
        lbl_g = QLabel("HISTORICO DE EMOCIONES · ULTIMOS 30 SEGUNDOS")
        lbl_g.setObjectName("seccion")
        gl.addWidget(lbl_g)
        self.grafico = GraficoTemporal(EMOCIONES, ventana_seg=30)
        self.grafico.setMinimumHeight(180)
        gl.addWidget(self.grafico, 1)
        col_izq.addWidget(graf_panel, 2)

        layout_cuerpo.addLayout(col_izq, 6)

        # Columna derecha (40%): emocion + barras + controles
        col_der = QVBoxLayout()
        col_der.setSpacing(14)

        self.card_emocion = CardEmocionDominante()
        col_der.addWidget(self.card_emocion)

        panel_barras = QFrame()
        panel_barras.setObjectName("card")
        bl = QVBoxLayout(panel_barras)
        bl.setContentsMargins(20, 16, 20, 16)
        bl.setSpacing(2)
        lbl_b = QLabel("PROBABILIDADES POR CLASE")
        lbl_b.setObjectName("seccion")
        bl.addWidget(lbl_b)
        bl.addSpacing(6)

        self.barras = {}
        for nombre in EMOCIONES:
            color = P.COLOR_EMOCION.get(nombre, P.TEAL)
            barra = BarraProbabilidad(nombre, color)
            self.barras[nombre] = barra
            bl.addWidget(barra)

        col_der.addWidget(panel_barras, 1)

        # Botones
        ctrl_panel = QFrame()
        ctrl_panel.setObjectName("card")
        cl = QHBoxLayout(ctrl_panel)
        cl.setContentsMargins(14, 10, 14, 10)
        cl.setSpacing(10)

        from PyQt6.QtCore import QSize
        self._icono_pausa = iconos.icono_pausa(P.TEXT_PRIMARY)
        self._icono_play = iconos.icono_play(P.BG_DARK)

        self.btn_pausar = QPushButton(self._icono_pausa, "  Pausar")
        self.btn_pausar.clicked.connect(self._toggle_pausa)
        self.btn_capturar = QPushButton(iconos.icono_camara(P.TEXT_PRIMARY), "  Captura")
        self.btn_capturar.clicked.connect(self._capturar)
        self.btn_reset = QPushButton(iconos.icono_reset(P.TEXT_PRIMARY), "  Reiniciar")
        self.btn_reset.clicked.connect(self._reset)
        self.btn_salir = QPushButton(iconos.icono_cerrar(P.BG_DARK), "  Salir")
        self.btn_salir.setObjectName("primario")
        self.btn_salir.clicked.connect(self.close)

        for b in (self.btn_pausar, self.btn_capturar, self.btn_reset, self.btn_salir):
            b.setIconSize(QSize(16, 16))
            cl.addWidget(b) if b is not self.btn_salir else None
        cl.addStretch()
        cl.addWidget(self.btn_salir)
        col_der.addWidget(ctrl_panel)

        layout_cuerpo.addLayout(col_der, 4)

        # Status bar
        self.status_lbl = QLabel(self._texto_status())
        self.status_lbl.setObjectName("footerTexto")
        self.statusBar().addWidget(self.status_lbl)
        self.statusBar().setSizeGripEnabled(False)

    def _crear_header(self):
        bar = QFrame()
        bar.setObjectName("headerBar")
        bar.setFixedHeight(72)
        h = QHBoxLayout(bar)
        h.setContentsMargins(22, 12, 22, 12)
        h.setSpacing(14)

        v = QVBoxLayout()
        v.setSpacing(2)
        badges = QHBoxLayout()
        badges.setSpacing(8)
        for txt in ("INSTITUTO TECNOLOGICO DE MORELIA", "TALLER DE INVESTIGACION II",
                    "COMPUTACION AFECTIVA"):
            b = QLabel(txt)
            b.setObjectName("badge")
            badges.addWidget(b)
        badges.addStretch()
        badges_w = QWidget()
        badges_w.setLayout(badges)
        v.addWidget(badges_w)

        tit = QLabel("Deteccion de Emociones por Vision Computacional")
        tit.setObjectName("titulo")
        v.addWidget(tit)

        h.addLayout(v)
        h.addStretch()

        # Estado del modelo
        v2 = QVBoxLayout()
        v2.setSpacing(2)
        v2.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.lbl_modelo = QLabel(f"Modelo: {os.path.basename(self.ruta_modelo)}")
        self.lbl_modelo.setObjectName("subtitulo")
        self.lbl_modelo.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.lbl_estado = QLabel("● Activo")
        self.lbl_estado.setStyleSheet(f"color: {P.TEAL}; font-weight: 700; font-size: 13px;")
        self.lbl_estado.setAlignment(Qt.AlignmentFlag.AlignRight)
        v2.addWidget(self.lbl_estado)
        v2.addWidget(self.lbl_modelo)
        if self.con_db:
            self.lbl_sesion_db = QLabel(f"BD: sesion {self.codigo_sesion}")
            self.lbl_sesion_db.setStyleSheet(f"color: {P.PURPLE}; font-size: 11px; font-weight: 600;")
            self.lbl_sesion_db.setAlignment(Qt.AlignmentFlag.AlignRight)
            v2.addWidget(self.lbl_sesion_db)
        h.addLayout(v2)

        return bar

    # ---------- Handlers ----------
    def _on_frame(self, frame_bgr, rostro, probs, fps, latencia, t_seg):
        self._frame_actual = frame_bgr
        self.total_frames += 1

        if rostro is not None and probs is not None:
            self.frames_con_rostro += 1
            idx = int(np.argmax(probs))
            etiqueta = EMOCIONES[idx]
            self.conteo_emociones[etiqueta] += 1
            self.vista_video.set_frame(frame_bgr, rostro, etiqueta, float(probs[idx]))
            self.card_emocion.actualizar(etiqueta, float(probs[idx]))
            for i, nombre in enumerate(EMOCIONES):
                self.barras[nombre].actualizar(float(probs[i]), es_top=(i == idx))
            self.grafico.push(t_seg, probs)
        else:
            self.vista_video.set_frame(frame_bgr, None, None, 0.0)
            self.card_emocion.limpiar()
            for nombre in EMOCIONES:
                self.barras[nombre].actualizar(0.0, es_top=False)
            self.grafico.push_vacio(t_seg)

        self.kpi_fps.set_valor(f"{fps:.1f}")
        self.kpi_latencia.set_valor(f"{latencia:.0f} ms")
        tasa = (self.frames_con_rostro / max(1, self.total_frames)) * 100
        self.kpi_deteccion.set_valor(f"{tasa:.0f}%")

    def _on_error(self, msg):
        self.lbl_estado.setText("● Error")
        self.lbl_estado.setStyleSheet(f"color: {P.CORAL}; font-weight: 700;")
        self.status_lbl.setText(msg)

    def _tick_sesion(self):
        seg = int(time.time() - self.t_inicio_sesion)
        mm, ss = divmod(seg, 60)
        self.kpi_duracion.set_valor(f"{mm:02d}:{ss:02d}")
        self.status_lbl.setText(self._texto_status())

    def _texto_status(self):
        emos = ", ".join(
            f"{e}: {n}" for e, n in
            sorted(self.conteo_emociones.items(), key=lambda kv: -kv[1])[:3]
            if n > 0
        )
        if not emos:
            emos = "sin datos aun"
        return f"Sesion: {emos}   ·   Frames: {self.total_frames}"

    def _toggle_pausa(self):
        self._pausado = not self._pausado
        self.worker.pausar(self._pausado)
        if self._pausado:
            self.btn_pausar.setIcon(iconos.icono_play(P.TEXT_PRIMARY))
            self.btn_pausar.setText("  Reanudar")
            self.lbl_estado.setText("● Pausado")
            self.lbl_estado.setStyleSheet(f"color: {P.YELLOW}; font-weight: 700;")
        else:
            self.btn_pausar.setIcon(iconos.icono_pausa(P.TEXT_PRIMARY))
            self.btn_pausar.setText("  Pausar")
            self.lbl_estado.setText("● Activo")
            self.lbl_estado.setStyleSheet(f"color: {P.TEAL}; font-weight: 700;")

    def _capturar(self):
        carpeta = os.path.abspath("capturas")
        os.makedirs(carpeta, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ruta = os.path.join(carpeta, f"sesion_{stamp}.png")
        pix = self.grab()
        pix.save(ruta, "PNG")
        self.status_lbl.setText(f"Captura guardada en: {ruta}")

    def _reset(self):
        self.total_frames = 0
        self.frames_con_rostro = 0
        self.conteo_emociones = {e: 0 for e in EMOCIONES}
        self.t_inicio_sesion = time.time()

    def closeEvent(self, event):
        self.worker.detener()
        self.worker.wait(2000)
        event.accept()


def lanzar(ruta_modelo, indice_camara=0, con_db=False):
    app = QApplication.instance() or QApplication([])
    app.setStyle("Fusion")
    win = VentanaPrincipal(ruta_modelo, indice_camara, con_db=con_db)
    win.show()
    return app.exec()
