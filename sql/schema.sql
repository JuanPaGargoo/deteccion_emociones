-- ============================================================================
-- Schema de base de datos para el sistema de deteccion de emociones - ITM
-- Taller de Investigacion II
--
-- Diseno alineado con la Ley General de Proteccion de Datos Personales en
-- Posesion de Sujetos Obligados (LGPDPPSO, DOF 2017) y la Seccion 8.5 del
-- protocolo de investigacion: NO se almacenan imagenes faciales, unicamente
-- las predicciones del modelo y metadatos tecnicos, disociados del titular
-- mediante un codigo pseudoanonimo.
-- ============================================================================

-- Base de datos
-- Ejecutar como superusuario:
--   CREATE DATABASE emociones;
--   \c emociones

-- ----------------------------------------------------------------------------
-- Tabla: sesiones
-- ----------------------------------------------------------------------------
-- Cada fila representa UNA prediccion individual del modelo durante una
-- sesion de validacion con un participante.
--
-- Principio aplicado: minimizacion de datos (LGPDPPSO art. 18).
-- Solo se persiste lo estrictamente necesario para evaluar el desempeno del
-- sistema en condiciones reales.
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS sesiones (
    id            BIGSERIAL    PRIMARY KEY,
    codigo_anon   TEXT         NOT NULL,
    ts            TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    emocion       TEXT         NOT NULL,
    probabilidad  REAL         NOT NULL CHECK (probabilidad BETWEEN 0 AND 1),
    fps           REAL,
    CONSTRAINT chk_emocion_valida CHECK (
        emocion IN ('Enojo','Asco','Miedo','Alegria','Tristeza','Sorpresa','Neutral')
    )
);

COMMENT ON TABLE sesiones IS
    'Registros de predicciones del clasificador durante sesiones de validacion. '
    'No contiene imagenes ni datos identificables del participante.';

COMMENT ON COLUMN sesiones.id           IS 'Identificador unico autoincremental.';
COMMENT ON COLUMN sesiones.codigo_anon  IS 'Codigo pseudoanonimo del participante (UUID truncado).';
COMMENT ON COLUMN sesiones.ts           IS 'Timestamp de la prediccion (zona horaria del servidor).';
COMMENT ON COLUMN sesiones.emocion      IS 'Etiqueta de emocion predicha por el modelo.';
COMMENT ON COLUMN sesiones.probabilidad IS 'Confianza del modelo en la prediccion (0..1).';
COMMENT ON COLUMN sesiones.fps          IS 'FPS observados en el momento de la prediccion.';

-- ----------------------------------------------------------------------------
-- Indices
-- ----------------------------------------------------------------------------
-- Permiten consultas eficientes por participante y por rango temporal
-- durante el analisis estadistico de las sesiones.

CREATE INDEX IF NOT EXISTS ix_sesiones_codigo ON sesiones (codigo_anon);
CREATE INDEX IF NOT EXISTS ix_sesiones_ts     ON sesiones (ts);
CREATE INDEX IF NOT EXISTS ix_sesiones_emocion ON sesiones (emocion);
