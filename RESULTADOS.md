# Resultados experimentales

> Documento de soporte para la **Sección de Resultados** del reporte de Taller
> de Investigación II — ITM. Listo para adaptar al cuerpo del documento final.

## 1. Configuración experimental

| Elemento | Valor |
|---|---|
| Dataset | FER-2013 (Goodfellow et al., 2013) |
| Tamaño total | 35,887 imágenes (28,709 entrenamiento / 3,589 validación / 3,589 prueba) |
| Resolución | 48 × 48 píxeles, escala de grises |
| Clases | 7 (Ekman + Neutral) |
| Arquitectura | CNN tipo VGG mini (3 bloques Conv + BatchNorm + Dropout) |
| Parámetros entrenables | 3,510,215 |
| Optimizador | Adam (lr inicial 1×10⁻³) |
| Función de pérdida | Categorical Crossentropy |
| Regularización | L2 (1×10⁻⁴) + Dropout (0.25-0.5) + BatchNorm |
| Data augmentation | Rotación ±10°, traslación ±10%, zoom ±10%, flip horizontal |
| Class weighting | Balanced (compensa la subrepresentación de Asco) |
| Callbacks | EarlyStopping (patience=12), ReduceLROnPlateau (factor 0.5), ModelCheckpoint |
| Épocas máx. / efectivas | 80 / detenido por EarlyStopping |
| Hardware | Google Colab — GPU NVIDIA T4 |
| Tiempo total de entrenamiento | ≈ 35 minutos |

## 2. Resultado global

| Métrica | Valor |
|---|---|
| **Accuracy en test** | **68.85 %** |
| Macro avg F1-score | 0.675 |
| Weighted avg F1-score | 0.684 |

### Comparación con referentes

| Referencia | Accuracy en FER-2013 |
|---|---|
| Línea base humana (Goodfellow et al., 2013) | ≈ 65.5 % |
| **Modelo propuesto (este trabajo)** | **68.85 %** |
| Estado del arte red única (Khaireddin & Chen, 2021) | 73.28 % |

**Validación de la hipótesis:** la Sección 5 del protocolo plantea como umbral
el desempeño humano (≈ 65 %). El modelo lo **supera por 3.35 puntos
porcentuales**, validando la hipótesis de trabajo.

## 3. Desempeño por clase

| Clase | Precision | Recall | F1-score | Soporte |
|---|---:|---:|---:|---:|
| Enojo    | 0.608 | 0.648 | 0.627 |  491 |
| Asco     | 0.700 | 0.764 | 0.730 |   55 |
| Miedo    | 0.608 | 0.388 | 0.474 |  528 |
| Alegría  | 0.911 | 0.867 | 0.889 |  879 |
| Tristeza | 0.567 | 0.544 | 0.555 |  594 |
| Sorpresa | 0.757 | 0.808 | 0.781 |  416 |
| Neutral  | 0.592 | 0.775 | 0.671 |  626 |

### Análisis cualitativo

- **Alegría (F1 = 0.889)** es la clase mejor reconocida. Esto se alinea con la
  literatura: la sonrisa activa Unidades de Acción (AU6, AU12 del FACS)
  altamente distintivas y poco confundibles con otras expresiones.

- **Sorpresa (F1 = 0.781)** y **Asco (F1 = 0.730)** también alcanzan buen
  desempeño. El caso de Asco es notable considerando su fuerte
  subrepresentación (apenas 55 muestras en el test set). El balanceo por
  pesos de clase aplicado durante el entrenamiento mitigó este desbalance.

- **Miedo (F1 = 0.474)** es la emoción más difícil. La matriz de confusión
  muestra que se confunde principalmente con **Tristeza (20 %)** y
  **Sorpresa (11 %)**. Este resultado es consistente con Li y Deng (2020),
  quienes documentan que Miedo es históricamente la clase más confundida en
  FER-2013 por su solapamiento visual con expresiones de alta activación
  negativa.

- **Tristeza (F1 = 0.555)** se confunde mayormente con **Neutral (24 %)**.
  Es esperable: la baja activación facial de la tristeza —cejas caídas,
  comisuras bajas— puede no ser detectable cuando el sujeto la expresa con
  intensidad moderada, asemejándose visualmente al estado neutro.

- **Enojo (F1 = 0.627)** muestra dispersión hacia Neutral (14 %) y Tristeza
  (10 %), reflejando la dificultad de distinguir expresiones negativas de
  baja a moderada intensidad sin contexto.

## 4. Matriz de confusión

Ver `models/matriz_confusion.png`.

Lectura sintética de la diagonal (recall por clase, en %):

```
Alegría  87
Sorpresa 81
Neutral  77
Asco     76
Enojo    65
Tristeza 54
Miedo    39
```

## 5. Métricas de inferencia en tiempo real

Medidas sobre la aplicación final ejecutada en hardware estándar (sin GPU
dedicada para inferencia):

- **FPS sostenidos:** 17-30 fps (depende de la cámara y resolución)
- **Latencia de inferencia (modelo solo):** < 10 ms por frame
- **Latencia de pipeline completo (captura → bbox → inferencia → UI):** ≈ 30-40 ms

Estos valores cumplen ampliamente con los requisitos de operación en tiempo
real establecidos en la Sección 8.3 del protocolo.

## 6. Cumplimiento de la hipótesis

> *"...alcanzará una exactitud (accuracy) igual o superior al 65 % en la
> clasificación de las seis emociones básicas..."*  
> — Sección 5, Hipótesis

**Resultado:** 68.85 % ≥ 65 % → **Hipótesis validada.**

## 7. Limitaciones documentadas

1. **Sesgo demográfico del dataset:** FER-2013 contiene un sesgo conocido
   hacia ciertos grupos demográficos, lo que puede afectar la
   generalización del modelo a poblaciones distintas (Li & Deng, 2020).

2. **Resolución limitada (48×48):** la baja resolución original del dataset
   impone un techo al desempeño alcanzable. Trabajos posteriores podrían
   beneficiarse de AffectNet (Mollahosseini et al., 2017) o RAF-DB.

3. **Distinción Miedo/Sorpresa:** la confusión entre estas dos categorías
   es un problema abierto en la literatura, no exclusivo de este modelo.

4. **Condiciones de iluminación:** el modelo no se entrenó con augmentation
   de iluminación severa, por lo que su desempeño en condiciones de luz
   extremas (contraluz, oscuridad) puede degradarse.

## 8. Trabajo futuro

- Fine-tuning con AffectNet para mejorar generalización a condiciones reales.
- Exploración de Vision Transformers (Dosovitskiy et al., 2021).
- Modelo dimensional (valencia-arousal) como complemento al categorial.
- Recolección de un dataset propio en el contexto del ITM para reducir
  sesgo demográfico.
