-- ============================================================================
-- Consultas de ejemplo para analisis de las sesiones de validacion
-- Sistema de deteccion de emociones - ITM, Taller de Investigacion II
--
-- Estas consultas SQL permiten extraer estadisticas de las sesiones
-- registradas para incluir en el reporte final de validacion (Seccion 8.7
-- del protocolo).
-- ============================================================================

-- 1. Total de predicciones registradas
SELECT COUNT(*) AS total_predicciones FROM sesiones;

-- 2. Cantidad de sesiones distintas (participantes anonimos)
SELECT COUNT(DISTINCT codigo_anon) AS total_participantes FROM sesiones;

-- 3. Distribucion de emociones detectadas (frecuencia y porcentaje)
SELECT
    emocion,
    COUNT(*) AS detecciones,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS porcentaje
FROM sesiones
GROUP BY emocion
ORDER BY detecciones DESC;

-- 4. Probabilidad promedio por emocion (confianza del modelo)
SELECT
    emocion,
    ROUND(AVG(probabilidad)::numeric, 3) AS confianza_promedio,
    ROUND(MIN(probabilidad)::numeric, 3) AS confianza_minima,
    ROUND(MAX(probabilidad)::numeric, 3) AS confianza_maxima,
    COUNT(*) AS muestras
FROM sesiones
GROUP BY emocion
ORDER BY confianza_promedio DESC;

-- 5. Duracion de cada sesion (primer y ultimo registro)
SELECT
    codigo_anon,
    MIN(ts) AS inicio,
    MAX(ts) AS fin,
    EXTRACT(EPOCH FROM (MAX(ts) - MIN(ts)))::int AS duracion_segundos,
    COUNT(*) AS predicciones
FROM sesiones
GROUP BY codigo_anon
ORDER BY inicio DESC;

-- 6. Emocion dominante por sesion (cual emocion aparece mas en cada sesion)
WITH conteo_por_sesion AS (
    SELECT
        codigo_anon,
        emocion,
        COUNT(*) AS frecuencia,
        ROW_NUMBER() OVER (PARTITION BY codigo_anon ORDER BY COUNT(*) DESC) AS rn
    FROM sesiones
    GROUP BY codigo_anon, emocion
)
SELECT codigo_anon, emocion AS emocion_dominante, frecuencia
FROM conteo_por_sesion
WHERE rn = 1
ORDER BY frecuencia DESC;

-- 7. FPS promedio observado durante las sesiones
SELECT
    ROUND(AVG(fps)::numeric, 2) AS fps_promedio,
    ROUND(MIN(fps)::numeric, 2) AS fps_minimo,
    ROUND(MAX(fps)::numeric, 2) AS fps_maximo
FROM sesiones
WHERE fps IS NOT NULL;

-- 8. Predicciones de alta confianza (>= 90%)
SELECT
    emocion,
    COUNT(*) AS alta_confianza
FROM sesiones
WHERE probabilidad >= 0.90
GROUP BY emocion
ORDER BY alta_confianza DESC;

-- 9. Predicciones de baja confianza (< 50%) — candidatas a confusion
SELECT
    emocion,
    COUNT(*) AS baja_confianza,
    ROUND(AVG(probabilidad)::numeric, 3) AS conf_promedio
FROM sesiones
WHERE probabilidad < 0.50
GROUP BY emocion
ORDER BY baja_confianza DESC;

-- 10. Borrado seguro al concluir el estudio (LGPDPPSO art. 25)
-- Ejecutar solo cuando la fase de validacion haya terminado y los datos
-- agregados ya esten documentados en el reporte final.
--
--   TRUNCATE TABLE sesiones RESTART IDENTITY;
--
-- O para eliminar un participante especifico que ejercio su derecho ARCO de
-- Cancelacion:
--
--   DELETE FROM sesiones WHERE codigo_anon = '<codigo_aqui>';
