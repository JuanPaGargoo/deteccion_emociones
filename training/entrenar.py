"""Entrenamiento de la CNN sobre FER-2013.

Uso local:
  python -m training.entrenar

En Colab:
  Ver notebook: training/colab_entrenamiento.ipynb
"""
import os
import sys

# Permite ejecutar como script suelto
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from sklearn.utils.class_weight import compute_class_weight
from tensorflow.keras.callbacks import (
    EarlyStopping,
    ModelCheckpoint,
    ReduceLROnPlateau,
)
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.preprocessing.image import ImageDataGenerator

from src.modelo import construir_cnn, NUM_CLASES
from training.cargar_fer2013 import cargar

RUTA_MODELO = os.path.join("models", "cnn_fer2013.h5")
EPOCAS = 80
BATCH = 64
LR_INICIAL = 1e-3


def main():
    print("[1/4] Cargando FER-2013...")
    (Xtr, ytr), (Xv, yv), (Xte, yte) = cargar()
    print(f"      Train={Xtr.shape}  Val={Xv.shape}  Test={Xte.shape}")

    print("[2/4] Calculando pesos de clase (FER-2013 esta desbalanceado)...")
    y_int = np.argmax(ytr, axis=1)
    pesos = compute_class_weight("balanced", classes=np.arange(NUM_CLASES), y=y_int)
    pesos_dict = {i: float(p) for i, p in enumerate(pesos)}
    print(f"      Pesos: {pesos_dict}")

    print("[3/4] Construyendo modelo...")
    modelo = construir_cnn()
    modelo.compile(
        optimizer=Adam(learning_rate=LR_INICIAL),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    modelo.summary()

    aug = ImageDataGenerator(
        rotation_range=10,
        width_shift_range=0.1,
        height_shift_range=0.1,
        zoom_range=0.1,
        horizontal_flip=True,
    )

    os.makedirs("models", exist_ok=True)
    callbacks = [
        EarlyStopping(monitor="val_accuracy", patience=12, restore_best_weights=True),
        ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=5, min_lr=1e-6),
        ModelCheckpoint(RUTA_MODELO, monitor="val_accuracy", save_best_only=True),
    ]

    print("[4/4] Entrenando...")
    modelo.fit(
        aug.flow(Xtr, ytr, batch_size=BATCH),
        validation_data=(Xv, yv),
        epochs=EPOCAS,
        class_weight=pesos_dict,
        callbacks=callbacks,
        verbose=1,
    )

    print("\nEvaluacion en test:")
    loss, acc = modelo.evaluate(Xte, yte, verbose=0)
    print(f"  loss={loss:.4f}  accuracy={acc:.4f}")
    print(f"Modelo guardado en {RUTA_MODELO}")


if __name__ == "__main__":
    main()
