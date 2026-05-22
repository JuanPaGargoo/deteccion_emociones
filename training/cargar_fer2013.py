"""Carga FER-2013 desde el CSV oficial (Kaggle).

Descarga manual:
  https://www.kaggle.com/datasets/msambare/fer2013
  o el csv 'fer2013.csv' (columnas: emotion, pixels, Usage).

Coloca el archivo en: data/fer2013/fer2013.csv
"""
import os
import numpy as np
import pandas as pd

RUTA_CSV = os.path.join("data", "fer2013", "fer2013.csv")
TAMANO = 48
NUM_CLASES = 7


def _pixels_a_array(serie_pixels):
    arr = np.empty((len(serie_pixels), TAMANO, TAMANO, 1), dtype=np.float32)
    for i, fila in enumerate(serie_pixels):
        valores = np.fromstring(fila, sep=" ", dtype=np.float32)
        arr[i, :, :, 0] = valores.reshape(TAMANO, TAMANO)
    return arr / 255.0


def cargar(ruta_csv=RUTA_CSV):
    if not os.path.isfile(ruta_csv):
        raise FileNotFoundError(
            f"No encuentro {ruta_csv}. Descarga FER-2013 desde Kaggle y "
            "colocalo como data/fer2013/fer2013.csv"
        )
    df = pd.read_csv(ruta_csv)
    columnas = {c.lower(): c for c in df.columns}
    col_emo = columnas.get("emotion", "emotion")
    col_pix = columnas.get("pixels", "pixels")
    col_uso = columnas.get("usage", "Usage")

    train = df[df[col_uso] == "Training"]
    val = df[df[col_uso] == "PublicTest"]
    test = df[df[col_uso] == "PrivateTest"]

    from tensorflow.keras.utils import to_categorical

    X_train = _pixels_a_array(train[col_pix].values)
    y_train = to_categorical(train[col_emo].values, NUM_CLASES)
    X_val = _pixels_a_array(val[col_pix].values)
    y_val = to_categorical(val[col_emo].values, NUM_CLASES)
    X_test = _pixels_a_array(test[col_pix].values)
    y_test = to_categorical(test[col_emo].values, NUM_CLASES)

    return (X_train, y_train), (X_val, y_val), (X_test, y_test)


if __name__ == "__main__":
    (Xtr, ytr), (Xv, yv), (Xte, yte) = cargar()
    print(f"Train: {Xtr.shape}, Val: {Xv.shape}, Test: {Xte.shape}")
