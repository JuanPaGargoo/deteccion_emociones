# Como entrenar el modelo en Google Colab

Esta es la guia paso a paso. Tarda ~30-45 minutos en GPU T4 (gratis).

## 1. Obtener FER-2013

**Opcion A - Kaggle (recomendado):**

1. Ve a https://www.kaggle.com/datasets/msambare/fer2013
2. Inicia sesion en Kaggle (cuenta gratis con tu correo).
3. Descarga el archivo `archive.zip`.
4. Dentro veras carpetas `train/` y `test/` con imagenes PNG.

**Pero el codigo espera el formato CSV historico** (un solo archivo `fer2013.csv`
con columnas emotion, pixels, Usage). Hay dos opciones:

### Opcion A.1 - Usar el CSV original (mas facil)

Otra version del dataset, ya en formato CSV (35,887 filas):
- https://www.kaggle.com/datasets/deadskull7/fer2013

Descarga `fer2013.csv` directamente.

### Opcion A.2 - Convertir PNG a CSV (si solo conseguiste el archive.zip)

Script auxiliar (ya te lo dejo abajo).

## 2. Subir a Google Drive

1. Abre https://drive.google.com
2. Crea una carpeta `fer2013/`
3. Sube `fer2013.csv` ahi.

Tu ruta final debe ser:
```
MyDrive/fer2013/fer2013.csv
```

## 3. Abrir el notebook en Colab

1. Ve a https://colab.research.google.com
2. **Archivo > Subir notebook**
3. Selecciona `training/colab_entrenamiento.ipynb` (de tu carpeta del proyecto).

## 4. Activar la GPU

En Colab:
- **Entorno de ejecucion > Cambiar tipo de entorno de ejecucion**
- En "Acelerador de hardware" elige **T4 GPU**
- Guarda.

## 5. Ejecutar todas las celdas

- **Entorno de ejecucion > Ejecutar todas**
- Te pedira autorizar el acceso a Google Drive: aceptar.
- La primera vez tarda mas porque instala TensorFlow.

## 6. Descargar el modelo entrenado

Al terminar:
1. Ve al panel izquierdo de Colab > icono de carpeta.
2. Navega a `drive/MyDrive/fer2013/cnn_fer2013.h5`.
3. Click derecho > Descargar.

## 7. Colocarlo en tu PC

Pon el archivo en:
```
C:\Users\juanp\Documents\workspace\deteccion_emociones\models\cnn_fer2013.h5
```

## 8. Probar

```powershell
cd C:\Users\juanp\Documents\workspace\deteccion_emociones
.\.venv\Scripts\Activate.ps1
python main.py
```

Se abrira la ventana con tu camara y la deteccion en tiempo real.

## Si conseguiste el archive.zip (PNGs) en vez del CSV

Convertirlo a CSV con este script en Colab antes de entrenar:

```python
import os, csv, numpy as np
from PIL import Image

ETIQUETAS = {'angry':0, 'disgust':1, 'fear':2, 'happy':3, 'sad':4, 'surprise':5, 'neutral':6}
RAIZ = '/content/archive'  # donde extrajiste el zip

filas = [('emotion','pixels','Usage')]
for usage, carpeta in [('Training','train'), ('PrivateTest','test')]:
    base = os.path.join(RAIZ, carpeta)
    for emo, idx in ETIQUETAS.items():
        d = os.path.join(base, emo)
        if not os.path.isdir(d): continue
        for f in os.listdir(d):
            img = Image.open(os.path.join(d, f)).convert('L').resize((48,48))
            px = ' '.join(map(str, np.array(img).flatten().tolist()))
            filas.append((idx, px, usage))

with open('/content/drive/MyDrive/fer2013/fer2013.csv', 'w', newline='') as fh:
    csv.writer(fh).writerows(filas)
print(f'Escritas {len(filas)-1} filas')
```

Luego corres el notebook normal.
