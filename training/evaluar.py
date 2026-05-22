"""Evaluacion: accuracy, F1 por clase y matriz de confusion."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix
from tensorflow.keras.models import load_model

from src.modelo import EMOCIONES
from training.cargar_fer2013 import cargar

RUTA_MODELO = os.path.join("models", "cnn_fer2013.h5")


def main():
    (_, _), (_, _), (Xte, yte) = cargar()
    modelo = load_model(RUTA_MODELO)

    y_pred = np.argmax(modelo.predict(Xte, verbose=0), axis=1)
    y_true = np.argmax(yte, axis=1)

    print(classification_report(y_true, y_pred, target_names=EMOCIONES, digits=3))

    cm = confusion_matrix(y_true, y_pred, normalize="true")
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt=".2f", cmap="Blues",
                xticklabels=EMOCIONES, yticklabels=EMOCIONES)
    plt.xlabel("Predicho")
    plt.ylabel("Real")
    plt.title("Matriz de confusion normalizada - FER-2013")
    plt.tight_layout()
    salida = os.path.join("models", "matriz_confusion.png")
    plt.savefig(salida, dpi=120)
    print(f"Matriz guardada en {salida}")


if __name__ == "__main__":
    main()
