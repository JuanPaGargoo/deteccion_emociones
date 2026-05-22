"""Orquestador principal: captura -> deteccion -> preprocesamiento -> clasificacion -> UI -> BD.

Uso:
    python main.py                  (sin registro en BD)
    python main.py --con-db         (activa registro en PostgreSQL)
    python main.py --modelo ruta.h5 (modelo alternativo)

Salir: tecla Q o ESC.
"""
import argparse
import os
import time

from src.captura import Camara
from src.deteccion_facial import DetectorFacial
from src.preprocesamiento import preprocesar, recortar_rostro
from src.modelo import ClasificadorEmociones
from src import interfaz

RUTA_MODELO_DEFECTO = os.path.join("models", "cnn_fer2013.h5")


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--modelo", default=RUTA_MODELO_DEFECTO,
                   help="Ruta al .h5 entrenado")
    p.add_argument("--con-db", action="store_true",
                   help="Registrar predicciones en PostgreSQL")
    p.add_argument("--camara", type=int, default=0, help="Indice de camara")
    return p.parse_args()


def main():
    args = parse_args()

    print(f"Cargando modelo: {args.modelo}")
    clasificador = ClasificadorEmociones(args.modelo)
    detector = DetectorFacial(confianza_min=0.5)

    registrador = None
    if args.con_db:
        from src.db import RegistradorSesion, inicializar_schema, nuevo_codigo_anon
        inicializar_schema()
        codigo = nuevo_codigo_anon()
        registrador = RegistradorSesion(codigo)
        print(f"Sesion anonimizada: {codigo}")

    print("Iniciando camara... (Q o ESC para salir)")
    t_anterior = time.time()
    fps = 0.0

    with Camara(indice=args.camara) as cam:
        try:
            while True:
                frame = cam.leer()
                if frame is None:
                    break

                t_actual = time.time()
                dt = t_actual - t_anterior
                if dt > 0:
                    fps = 0.9 * fps + 0.1 * (1.0 / dt)
                t_anterior = t_actual

                rostros = detector.detectar(frame)
                probs_panel = None

                for rostro in rostros[:1]:  # solo el primer rostro
                    roi = recortar_rostro(frame, rostro)
                    x = preprocesar(roi)
                    if x is None:
                        continue
                    idx, etiqueta, probs = clasificador.predecir(x)
                    interfaz.dibujar_rostro(frame, rostro, etiqueta, float(probs[idx]))
                    probs_panel = probs
                    if registrador is not None:
                        registrador.registrar(etiqueta, float(probs[idx]), fps)

                interfaz.dibujar_panel(frame, probs_panel, fps)
                tecla = interfaz.mostrar(frame)
                if tecla in (ord("q"), ord("Q"), 27):
                    break
        finally:
            interfaz.cerrar()
            detector.cerrar()
            if registrador is not None:
                registrador.descargar()


if __name__ == "__main__":
    main()
