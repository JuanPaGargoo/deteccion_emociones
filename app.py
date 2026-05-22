"""Aplicacion principal con interfaz profesional PyQt6.

Uso:
    python app.py                  (camara 0, modelo en models/cnn_fer2013.h5)
    python app.py --camara 1
    python app.py --modelo otro.h5
"""
import argparse
import os
import sys

from src.ui.ventana import lanzar


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--modelo", default=os.path.join("models", "cnn_fer2013.h5"))
    p.add_argument("--camara", type=int, default=0)
    p.add_argument("--con-db", action="store_true",
                   help="Registrar predicciones en PostgreSQL (requiere .env configurado)")
    args = p.parse_args()

    if not os.path.isfile(args.modelo):
        print(f"ERROR: No existe el modelo {args.modelo}")
        print("Descarga cnn_fer2013.h5 desde Drive y colocalo en models/")
        sys.exit(1)

    sys.exit(lanzar(args.modelo, args.camara, con_db=args.con_db))


if __name__ == "__main__":
    main()
