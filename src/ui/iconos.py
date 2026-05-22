"""Iconos vectoriales dibujados con QPainter. Sin dependencias externas."""
from PyQt6.QtCore import Qt, QRectF, QPointF, QSize
from PyQt6.QtGui import QIcon, QPainter, QPixmap, QColor, QPen, QBrush, QPainterPath


def _crear_pixmap(tamano=20):
    pix = QPixmap(tamano, tamano)
    pix.fill(Qt.GlobalColor.transparent)
    return pix


def _painter(pix):
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    return p


def icono_pausa(color="#FFFFFF", tamano=20):
    pix = _crear_pixmap(tamano)
    p = _painter(pix)
    p.setBrush(QBrush(QColor(color)))
    p.setPen(Qt.PenStyle.NoPen)
    w_barra = tamano * 0.22
    alto = tamano * 0.66
    y = (tamano - alto) / 2
    p.drawRoundedRect(QRectF(tamano * 0.26, y, w_barra, alto), 2, 2)
    p.drawRoundedRect(QRectF(tamano * 0.52, y, w_barra, alto), 2, 2)
    p.end()
    return QIcon(pix)


def icono_play(color="#FFFFFF", tamano=20):
    pix = _crear_pixmap(tamano)
    p = _painter(pix)
    p.setBrush(QBrush(QColor(color)))
    p.setPen(Qt.PenStyle.NoPen)
    tri = QPainterPath()
    pad = tamano * 0.28
    tri.moveTo(pad, pad * 0.85)
    tri.lineTo(tamano - pad, tamano / 2)
    tri.lineTo(pad, tamano - pad * 0.85)
    tri.closeSubpath()
    p.drawPath(tri)
    p.end()
    return QIcon(pix)


def icono_camara(color="#FFFFFF", tamano=20):
    pix = _crear_pixmap(tamano)
    p = _painter(pix)
    pen = QPen(QColor(color), 1.6)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    # Cuerpo de la camara
    x, y = tamano * 0.12, tamano * 0.30
    w, h = tamano * 0.76, tamano * 0.52
    p.drawRoundedRect(QRectF(x, y, w, h), 3, 3)
    # Saliente superior (visor)
    sx = x + w * 0.30
    sy = y - tamano * 0.10
    sw = w * 0.40
    sh = tamano * 0.10
    p.drawRoundedRect(QRectF(sx, sy, sw, sh), 1.5, 1.5)
    # Lente (circulo)
    cx = x + w / 2
    cy = y + h / 2 + tamano * 0.03
    r = tamano * 0.16
    p.setBrush(QBrush(QColor(color)))
    p.drawEllipse(QPointF(cx, cy), r, r)
    p.end()
    return QIcon(pix)


def icono_reset(color="#FFFFFF", tamano=20):
    pix = _crear_pixmap(tamano)
    p = _painter(pix)
    pen = QPen(QColor(color), 1.8)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    # Arco casi completo
    cx, cy = tamano / 2, tamano / 2
    r = tamano * 0.30
    rect = QRectF(cx - r, cy - r, r * 2, r * 2)
    # angulos en 1/16 de grado: empieza en 50 grados, barre 280 grados
    p.drawArc(rect, 50 * 16, 280 * 16)
    # Flecha en el extremo
    import math
    ang = math.radians(50)
    px = cx + r * math.cos(ang)
    py = cy - r * math.sin(ang)
    s = tamano * 0.12
    p.setBrush(QBrush(QColor(color)))
    p.setPen(Qt.PenStyle.NoPen)
    flecha = QPainterPath()
    flecha.moveTo(px, py)
    flecha.lineTo(px - s, py - s * 0.4)
    flecha.lineTo(px - s * 0.4, py + s)
    flecha.closeSubpath()
    p.drawPath(flecha)
    p.end()
    return QIcon(pix)


def icono_cerrar(color="#FFFFFF", tamano=20):
    pix = _crear_pixmap(tamano)
    p = _painter(pix)
    pen = QPen(QColor(color), 1.8)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen)
    pad = tamano * 0.30
    p.drawLine(QPointF(pad, pad), QPointF(tamano - pad, tamano - pad))
    p.drawLine(QPointF(tamano - pad, pad), QPointF(pad, tamano - pad))
    p.end()
    return QIcon(pix)
