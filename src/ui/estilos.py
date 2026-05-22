"""Stylesheets QSS para PyQt6."""
from . import paleta as P


GLOBAL_QSS = f"""
QMainWindow, QStatusBar {{
    background-color: {P.BG_DARK};
}}

QWidget {{
    color: {P.TEXT_PRIMARY};
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}}

QLabel {{
    background-color: transparent;
}}

QFrame#panel {{
    background-color: {P.BG_PANEL};
    border: 1px solid {P.BORDER};
    border-radius: 14px;
}}

QFrame#card {{
    background-color: {P.BG_CARD};
    border: 1px solid {P.BORDER};
    border-radius: 12px;
}}

QFrame#card QLabel {{
    background-color: transparent;
}}

QFrame#headerBar {{
    background-color: {P.BG_PANEL};
    border-bottom: 1px solid {P.BORDER};
}}

QFrame#headerBar QLabel {{
    background-color: transparent;
}}

QLabel#titulo {{
    color: {P.TEXT_PRIMARY};
    font-size: 22px;
    font-weight: 700;
}}

QLabel#subtitulo {{
    color: {P.TEXT_SECONDARY};
    font-size: 12px;
}}

QLabel#badge {{
    background-color: {P.BG_PANEL_LIGHT};
    color: {P.TEAL};
    border-radius: 10px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
}}

QLabel#seccion {{
    color: {P.TEAL};
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
}}

QLabel#kpiValor {{
    color: {P.TEAL};
    font-size: 28px;
    font-weight: 800;
}}

QLabel#kpiLabel {{
    color: {P.TEXT_SECONDARY};
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
}}

QLabel#emocionGrande {{
    color: {P.TEAL};
    font-size: 42px;
    font-weight: 800;
}}

QLabel#emocionIcono {{
    font-size: 64px;
}}

QLabel#emocionProb {{
    color: {P.TEXT_SECONDARY};
    font-size: 14px;
    font-weight: 600;
}}

QLabel#nombreEmocion {{
    color: {P.TEXT_PRIMARY};
    font-size: 12px;
    font-weight: 600;
}}

QLabel#porcEmocion {{
    color: {P.TEXT_SECONDARY};
    font-size: 11px;
    font-weight: 600;
}}

QLabel#footerTexto {{
    color: {P.TEXT_MUTED};
    font-size: 11px;
}}

QPushButton {{
    background-color: {P.BG_PANEL_LIGHT};
    color: {P.TEXT_PRIMARY};
    border: 1px solid {P.BORDER};
    border-radius: 8px;
    padding: 8px 18px;
    font-size: 12px;
    font-weight: 600;
}}

QPushButton:hover {{
    background-color: {P.BORDER_LIGHT};
    border-color: {P.TEAL};
    color: {P.TEAL};
}}

QPushButton:pressed {{
    background-color: {P.BORDER};
}}

QPushButton#primario {{
    background-color: {P.TEAL};
    color: {P.BG_DARK};
    border: none;
}}

QPushButton#primario:hover {{
    background-color: {P.TEAL_DIM};
}}

QStatusBar {{
    background-color: {P.BG_PANEL};
    color: {P.TEXT_SECONDARY};
    border-top: 1px solid {P.BORDER};
}}
"""
