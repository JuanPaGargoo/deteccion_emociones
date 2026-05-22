# Deteccion de Emociones por Vision Computacional

> Sistema prototipo de reconocimiento de emociones faciales en tiempo real
> mediante Red Neuronal Convolucional, desarrollado en el marco del
> **Taller de Investigacion II** del Departamento de Sistemas y Computacion
> del **Instituto Tecnologico de Morelia**.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.17-FF6F00?logo=tensorflow&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-6.11-41CD52?logo=qt&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-336791?logo=postgresql&logoColor=white)
![Accuracy](https://img.shields.io/badge/FER--2013_accuracy-68.85%25-3BD4AE)

---

## Tabla de contenido

1. [Resumen](#1-resumen)
2. [Resultados](#2-resultados)
3. [Arquitectura](#3-arquitectura)
4. [Requisitos](#4-requisitos)
5. [Instalacion](#5-instalacion)
6. [Entrenar el modelo (Google Colab)](#6-entrenar-el-modelo-google-colab)
7. [Ejecutar la aplicacion](#7-ejecutar-la-aplicacion)
8. [Configurar PostgreSQL (opcional)](#8-configurar-postgresql-opcional)
9. [Estructura del proyecto](#9-estructura-del-proyecto)
10. [Marco legal y etica](#10-marco-legal-y-etica)
11. [Autores y creditos](#11-autores-y-creditos)

---

## 1. Resumen

El sistema captura video de la camara web, detecta el rostro del usuario y
clasifica su expresion en una de **siete emociones** (alegria, tristeza,
enojo, sorpresa, miedo, asco, neutral) mediante una Red Neuronal
Convolucional entrenada sobre **FER-2013** (Goodfellow et al., 2013). Toda la
inferencia ocurre localmente; **no se transmiten ni almacenan imagenes
faciales**.

**Hipotesis validada:** el modelo alcanza **68.85 % de exactitud** en el
conjunto de prueba, superando la linea base humana de 65.5 % establecida en
la literatura del campo.

---

## 2. Resultados

| Metrica | Valor |
|---|---|
| Test accuracy | **68.85 %** |
| Weighted F1 | 0.684 |
| Macro F1 | 0.675 |
| Mejor clase | Alegria (F1 = 0.889) |
| Clase mas dificil | Miedo (F1 = 0.474) |
| Inferencia | < 10 ms / frame |
| FPS sostenidos | 17-30 |

**Comparacion con referentes:**

```
Humano (Goodfellow et al., 2013)  : 65.5 %
Este modelo                       : 68.85 %  <-- hipotesis validada
SOTA red unica (Khaireddin, 2021) : 73.28 %
```

Reporte completo en [RESULTADOS.md](RESULTADOS.md). Matriz de confusion
visual en [models/matriz_confusion.png](models/matriz_confusion.png).

---

## 3. Arquitectura

El sistema sigue una arquitectura modular de **cinco modulos** (Seccion 8.3
del protocolo) mas la capa de persistencia:

```
+-----------+    +-------------------+    +-------------------+    +--------+    +-----------+
|  CAMARA   | -> | DETECCION FACIAL  | -> | PREPROCESAMIENTO  | -> | MODELO | -> | INTERFAZ  |
|  OpenCV   |    | MediaPipe         |    | gris 48x48 norm.  |    | CNN    |    | PyQt6     |
+-----------+    +-------------------+    +-------------------+    +--------+    +-----------+
                                                                                       |
                                                                                       v
                                                                                +--------------+
                                                                                |  POSTGRESQL  |
                                                                                |  sesiones    |
                                                                                +--------------+
```

| Modulo | Tecnologia | Funcion |
|--------|------------|---------|
| Captura | OpenCV `VideoCapture` | Lee frames de la webcam (DSHOW/MSMF) |
| Deteccion facial | MediaPipe Face Detection | Localiza rostros con bounding box |
| Preprocesamiento | OpenCV + NumPy | Recorte, gris, resize 48x48, normalizado |
| Modelo | TensorFlow/Keras CNN | Clasifica en 7 emociones de Ekman + neutral |
| Interfaz | PyQt6 + pyqtgraph | Dashboard con video, KPIs y grafico temporal |
| Persistencia | PostgreSQL + psycopg2 | Registro disociado por sesion (LGPDPPSO) |

**Arquitectura del modelo CNN** (tipo VGG mini, 3.5M parametros):

```
Input (48,48,1)
 +-- Conv2D(64,3) + BN + ReLU x2 + MaxPool + Dropout(0.25)
 +-- Conv2D(128,3) + BN + ReLU x2 + MaxPool + Dropout(0.30)
 +-- Conv2D(256,3) + BN + ReLU x2 + MaxPool + Dropout(0.35)
 +-- Flatten + Dense(256) + BN + ReLU + Dropout(0.5)
 +-- Dense(7, softmax)
```

---

## 4. Requisitos

### Hardware

- Camara web (minimo 720p, recomendado 1080p @ 30 fps).
- CPU x86-64 moderna (cualquiera de los ultimos ~5 anos).
- **GPU NO requerida** para inferencia; util para entrenar (opcional).
- ~2 GB libres en disco.

### Software

- **Windows 10/11**, macOS o Linux.
- **Python 3.12** (TensorFlow 2.17 no soporta 3.13+ aun).
- **Git** para clonar el repo.
- **PostgreSQL 15+** (opcional, solo si se quiere persistir sesiones).

### Cuentas externas (para entrenamiento)

- Cuenta de **Google** (Colab + Drive, gratis).
- Cuenta de **Kaggle** (descarga del dataset, gratis).

---

## 5. Instalacion

### 5.1 Clonar el repositorio

```powershell
cd C:\Users\<tu_usuario>\Documents\workspace
git clone https://github.com/<usuario>/deteccion_emociones.git
cd deteccion_emociones
```

### 5.2 Crear entorno virtual

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Veras `(.venv)` al inicio del prompt.

### 5.3 Instalar dependencias

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

Tarda 5-8 minutos la primera vez (TensorFlow y MediaPipe son los mas
pesados).

### 5.4 Descargar el modelo pre-entrenado (opcional)

El modelo entrenado **NO se incluye en el repositorio** por su tamano
(~42 MB). Tienes dos opciones:

- **Opcion A — entrenar desde cero:** ver Seccion 6.
- **Opcion B — descargar uno ya entrenado:** [Release v1.0](#) (si esta
  disponible) y colocar `cnn_fer2013.h5` en `models/`.

---

## 6. Entrenar el modelo (Google Colab)

> Tiempo total: ~45 minutos. Costo: gratis.

Guia detallada en [COMO_ENTRENAR.md](COMO_ENTRENAR.md). Resumen:

### 6.1 Obtener FER-2013

Descargar el CSV desde Kaggle:
https://www.kaggle.com/datasets/deadskull7/fer2013

### 6.2 Subir a Google Drive

```
MyDrive/fer2013/fer2013.csv
```

### 6.3 Abrir Colab

1. Ir a https://colab.research.google.com
2. **Archivo > Subir cuaderno** y seleccionar
   `training/colab_entrenamiento.ipynb`.
3. **Entorno de ejecucion > Cambiar tipo > GPU T4 > Guardar**.
4. **Entorno de ejecucion > Ejecutar todas**.
5. Autorizar acceso a Drive cuando se solicite.

### 6.4 Descargar el modelo

Al terminar (~30-45 min), el archivo `cnn_fer2013.h5` queda en
`MyDrive/fer2013/`. Descargarlo a tu PC y moverlo a `models/`:

```powershell
Move-Item "$env:USERPROFILE\Downloads\cnn_fer2013.h5" `
          "models\cnn_fer2013.h5" -Force
```

---

## 7. Ejecutar la aplicacion

### 7.1 Probar la camara (sin modelo)

Verifica que la webcam y MediaPipe funcionen:

```powershell
python probar_camara.py
```

Debes ver tu cara con un rectangulo verde y el FPS en pantalla.

### 7.2 Aplicacion completa (interfaz profesional)

```powershell
python app.py
```

Se abrira el dashboard con:
- Video en vivo con bounding box del color de la emocion detectada.
- Card grande con la emocion dominante e icono.
- 7 barras animadas de probabilidad.
- Grafico temporal con el historico de los ultimos 30 segundos.
- KPIs: FPS, latencia de inferencia, tasa de deteccion, duracion.
- Botones: Pausar, Captura, Reiniciar, Salir.

**Atajos:**
- Salir: boton **Salir** o cerrar ventana.
- Captura: boton **Captura** -> se guarda en `capturas/sesion_<timestamp>.png`.

### 7.3 Aplicacion con registro en base de datos

```powershell
python app.py --con-db
```

Requiere `.env` configurado (ver Seccion 8). El header mostrara el codigo
pseudoanonimo de la sesion en color morado.

### 7.4 Opciones de linea de comandos

```powershell
python app.py --modelo otro_modelo.h5    # usar otro modelo
python app.py --camara 1                 # usar segunda camara
python app.py --con-db                   # activar registro en BD
```

### 7.5 Evaluar el modelo (matriz de confusion)

```powershell
python -m training.evaluar
```

Genera `models/matriz_confusion.png` y reporte detallado de
precision/recall/F1 por clase.

---

## 8. Configurar PostgreSQL (opcional)

Esta seccion es opcional. La aplicacion funciona sin BD. Solo activala si
quieres registrar las predicciones de las sesiones de validacion.

**Documentacion completa con justificacion LGPDPPSO:** ver
[docs/POSTGRESQL.md](docs/POSTGRESQL.md).

### 8.1 Instalar PostgreSQL

Descargar desde https://www.postgresql.org/download/windows/ (instalador de
EDB). Durante la instalacion:

- Componentes: **PostgreSQL Server**, **pgAdmin 4**, **Command Line Tools**.
- Contrasena del usuario `postgres`: anotala, la necesitas en el `.env`.
- Puerto: `5432`.

### 8.2 Crear la base de datos

```powershell
$env:PGPASSWORD='<tu_contrasena>'
$psql = "C:\Program Files\PostgreSQL\18\bin\psql.exe"

& $psql -U postgres -h localhost -c "CREATE DATABASE emociones;"
& $psql -U postgres -h localhost -d emociones -f sql/schema.sql
```

### 8.3 Configurar las credenciales

Copiar `.env.example` a `.env` y rellenar:

```ini
PG_HOST=localhost
PG_PORT=5432
PG_DB=emociones
PG_USER=postgres
PG_PASSWORD=<tu_contrasena>
```

### 8.4 Verificar registros

Mientras corre `app.py --con-db`, abrir otro PowerShell:

```powershell
$env:PGPASSWORD='<tu_contrasena>'
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" `
  -U postgres -h localhost -d emociones `
  -c "SELECT emocion, COUNT(*) FROM sesiones GROUP BY emocion ORDER BY COUNT(*) DESC;"
```

Consultas analiticas listas para el reporte de validacion en
[sql/consultas_ejemplo.sql](sql/consultas_ejemplo.sql).

---

## 9. Estructura del proyecto

```
deteccion_emociones/
+-- app.py                       Aplicacion principal (interfaz PyQt6)
+-- main.py                      Version simple (interfaz OpenCV cruda)
+-- probar_camara.py             Smoke test sin modelo
+-- requirements.txt             Dependencias Python
+-- .env.example                 Plantilla de credenciales BD
+-- COMO_ENTRENAR.md             Guia paso a paso de Colab
+-- RESULTADOS.md                Analisis completo de resultados
+-- README.md                    Este archivo
|
+-- src/                         Modulos del sistema
|   +-- captura.py               Modulo 1: OpenCV VideoCapture
|   +-- deteccion_facial.py      Modulo 2: MediaPipe
|   +-- preprocesamiento.py      Modulo 3: ROI -> gris -> 48x48
|   +-- modelo.py                Modulo 4: arquitectura CNN + inferencia
|   +-- db.py                    Persistencia PostgreSQL
|   +-- ui/                      Interfaz grafica profesional
|       +-- ventana.py           Ventana principal del dashboard
|       +-- video.py             Widget de video con bounding box suave
|       +-- widgets.py           Barras animadas, KPIs, card emocion
|       +-- grafico.py           Mini grafico temporal de 7 emociones
|       +-- worker.py            QThread de inferencia
|       +-- iconos.py            Iconos vectoriales (QPainter)
|       +-- paleta.py            Colores del dashboard
|       +-- estilos.py           Stylesheet QSS global
|
+-- training/                    Scripts de entrenamiento
|   +-- cargar_fer2013.py        Parser del CSV
|   +-- entrenar.py              Entrenamiento local
|   +-- evaluar.py               Matriz de confusion y metricas
|   +-- colab_entrenamiento.ipynb Notebook para Colab
|
+-- sql/
|   +-- schema.sql               DDL de la BD
|   +-- consultas_ejemplo.sql    10 queries analiticas
|
+-- models/                      Modelo entrenado (no incluido en git)
|   +-- matriz_confusion.png     Imagen de resultados
|   +-- reporte_clasificacion.txt
|
+-- docs/
|   +-- aviso_privacidad.md      Aviso de privacidad LGPDPPSO
|   +-- consentimiento_informado.md
|   +-- POSTGRESQL.md            Guia detallada de la BD
|
+-- data/                        Dataset (no incluido en git)
    +-- fer2013/                 fer2013.csv (descargar de Kaggle)
    +-- ckplus/
```

---

## 10. Marco legal y etica

El sistema se desarrolla en estricto apego a:

- **Ley General de Proteccion de Datos Personales en Posesion de Sujetos
  Obligados** (LGPDPPSO, DOF 26-ene-2017), por tratarse de una institucion
  publica.
- **Ley Federal de Proteccion de Datos Personales en Posesion de los
  Particulares** (LFPDPPP, 5-jul-2010), supletoriamente.

**Compromisos del proyecto:**

- **NO se almacenan imagenes faciales** en disco, cloud ni medios externos.
- Los unicos datos persistentes son la etiqueta de emocion predicha, su
  probabilidad y un codigo pseudoanonimo de 12 caracteres por participante.
- Cada participante firma [consentimiento informado](docs/consentimiento_informado.md)
  antes de cualquier sesion de validacion.
- El [aviso de privacidad](docs/aviso_privacidad.md) detalla finalidades,
  responsables y derechos ARCO.
- Borrado seguro de registros al concluir el estudio (principio de finalidad,
  LGPDPPSO art. 18).
- Codigo fuente publicado en repositorio publico para transparencia y
  replicabilidad cientifica (Seccion 8.8 del protocolo).

---

## 11. Autores y creditos

### Equipo del proyecto

| Rol | Nombre | N° de control |
|---|---|---|
| Estudiante | Juan Pablo Garcia Gonzalez | 22121328 |
| Estudiante | Garcia Ramirez Neftali Odin | 22121291 |

### Asesoria academica

- **Asesor externo:** Dr. Rogelio Ferreira Escutia
- **Asesor interno:** J. Guadalupe
- **Maestra de Teoria:** Kenia Aline Ayala Robles

### Institucion

Instituto Tecnologico de Morelia · Departamento de Sistemas y Computacion
Linea de Investigacion: Inteligencia Artificial
Asignatura: Taller de Investigacion II · Generacion 2026

### Referencias bibliograficas principales

- Picard, R. W. (1997). *Affective computing*. MIT Press.
- Ekman, P., & Friesen, W. V. (1971). Constants across cultures in the face
  and emotion. *Journal of Personality and Social Psychology*, 17(2), 124-129.
- Goodfellow, I. J., et al. (2013). Challenges in representation learning:
  A report on three machine learning contests. *Neural Networks*, 64, 59-63.
- Mollahosseini, A., Hasani, B., & Mahoor, M. H. (2017). AffectNet: A
  database for facial expression, valence, and arousal computing in the
  wild. *IEEE Transactions on Affective Computing*, 10(1), 18-31.
- Khaireddin, Y., & Chen, Z. (2021). *Facial emotion recognition: State of
  the art performance on FER2013* (arXiv:2105.03588).
- Li, S., & Deng, W. (2020). Deep facial expression recognition: A survey.
  *IEEE Transactions on Affective Computing*, 13(3), 1195-1215.

Lista completa en el protocolo del proyecto, Seccion 9.

---

## Licencia

Este proyecto se publica con fines academicos y de investigacion. El uso del
codigo se permite con atribucion. El modelo entrenado y los resultados
derivan del dataset FER-2013 (Goodfellow et al., 2013), de dominio publico.

---

<p align="center">
  <em>Construido para el Instituto Tecnologico de Morelia · 2026</em>
</p>
