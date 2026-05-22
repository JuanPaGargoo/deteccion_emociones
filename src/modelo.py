"""Modulo 4: Arquitectura CNN tipo VGG mini y carga del modelo entrenado.

Etiquetas de FER-2013 (orden estandar):
0 Angry, 1 Disgust, 2 Fear, 3 Happy, 4 Sad, 5 Surprise, 6 Neutral
"""
import os
import numpy as np

EMOCIONES = [
    "Enojo",
    "Asco",
    "Miedo",
    "Alegria",
    "Tristeza",
    "Sorpresa",
    "Neutral",
]
NUM_CLASES = len(EMOCIONES)


def construir_cnn(input_shape=(48, 48, 1), num_clases=NUM_CLASES):
    """CNN compacta tipo VGG mini. Pensada para FER-2013."""
    from tensorflow.keras import layers, models, regularizers

    reg = regularizers.l2(1e-4)
    m = models.Sequential(name="cnn_fer2013")
    m.add(layers.Input(shape=input_shape))

    # Bloque 1
    m.add(layers.Conv2D(64, 3, padding="same", kernel_regularizer=reg))
    m.add(layers.BatchNormalization())
    m.add(layers.Activation("relu"))
    m.add(layers.Conv2D(64, 3, padding="same", kernel_regularizer=reg))
    m.add(layers.BatchNormalization())
    m.add(layers.Activation("relu"))
    m.add(layers.MaxPooling2D())
    m.add(layers.Dropout(0.25))

    # Bloque 2
    m.add(layers.Conv2D(128, 3, padding="same", kernel_regularizer=reg))
    m.add(layers.BatchNormalization())
    m.add(layers.Activation("relu"))
    m.add(layers.Conv2D(128, 3, padding="same", kernel_regularizer=reg))
    m.add(layers.BatchNormalization())
    m.add(layers.Activation("relu"))
    m.add(layers.MaxPooling2D())
    m.add(layers.Dropout(0.30))

    # Bloque 3
    m.add(layers.Conv2D(256, 3, padding="same", kernel_regularizer=reg))
    m.add(layers.BatchNormalization())
    m.add(layers.Activation("relu"))
    m.add(layers.Conv2D(256, 3, padding="same", kernel_regularizer=reg))
    m.add(layers.BatchNormalization())
    m.add(layers.Activation("relu"))
    m.add(layers.MaxPooling2D())
    m.add(layers.Dropout(0.35))

    # Cabeza
    m.add(layers.Flatten())
    m.add(layers.Dense(256, kernel_regularizer=reg))
    m.add(layers.BatchNormalization())
    m.add(layers.Activation("relu"))
    m.add(layers.Dropout(0.5))
    m.add(layers.Dense(num_clases, activation="softmax"))
    return m


class ClasificadorEmociones:
    """Wrapper de inferencia."""

    def __init__(self, ruta_modelo):
        from tensorflow.keras.models import load_model
        if not os.path.isfile(ruta_modelo):
            raise FileNotFoundError(
                f"No existe el modelo en {ruta_modelo}. "
                "Entrena primero con training/entrenar.py o el notebook de Colab."
            )
        self.modelo = load_model(ruta_modelo)

    def predecir(self, x):
        """x: tensor (1, 48, 48, 1) ya normalizado. Devuelve (idx, label, probs)."""
        probs = self.modelo.predict(x, verbose=0)[0]
        idx = int(np.argmax(probs))
        return idx, EMOCIONES[idx], probs
