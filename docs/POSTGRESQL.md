# Persistencia en PostgreSQL

Esta guia explica **por que** el sistema utiliza PostgreSQL para registrar las
sesiones de validacion, **que** se almacena (y que no), y **como** instalar y
configurar la conexion.

## 1. Por que PostgreSQL

El protocolo de investigacion (Seccion 8.2.2) establece PostgreSQL 15+ como
sistema gestor de base de datos relacional para el almacenamiento estructurado
de registros de sesion. Esta eleccion se justifica en cuatro dimensiones:

### 1.1 Cumplimiento normativo (LGPDPPSO, DOF 2017)

La Ley General de Proteccion de Datos Personales en Posesion de Sujetos
Obligados clasifica los datos biometricos como **datos personales sensibles**.
El uso de un SGBD relacional con control de accesos, registro de operaciones y
cifrado en reposo permite materializar los siguientes principios obligatorios:

- **Seguridad** (art. 31): medidas administrativas, fisicas y tecnicas.
- **Confidencialidad** (art. 42): acceso restringido al equipo autorizado.
- **Finalidad** (art. 18): solo se persiste lo necesario para la evaluacion.
- **Calidad** (art. 23): tipos de datos estrictamente validados (CHECK).

### 1.2 Soporte para el analisis estadistico

La Seccion 8.7 del protocolo requiere reportar metricas agregadas (frecuencia
por emocion, FPS promedio, etc.). PostgreSQL provee SQL completo —incluyendo
funciones analiticas, window functions y agregaciones— para extraer estas
metricas directamente, sin postprocesamiento externo.

### 1.3 Disociacion del titular

El esquema usa un **codigo pseudoanonimo** (`codigo_anon`) como unico
identificador, generado aleatoriamente con `uuid.uuid4().hex[:12]`. No existe
una tabla que vincule este codigo con la identidad real del participante; esa
relacion se mantiene en papel fisico (consentimientos informados) bajo
custodia del equipo del proyecto, separadamente del sistema.

### 1.4 Disponibilidad y madurez

PostgreSQL es software libre, ampliamente adoptado en sector publico y
academia, con licencia permisiva y documentacion extensa. No agrega costos al
proyecto.

## 2. Que se guarda (y que NO)

### Se guarda

- Codigo pseudoanonimo del participante.
- Timestamp de cada prediccion.
- Etiqueta de la emocion predicha (1 de 7).
- Probabilidad asociada (0..1).
- FPS observados.

### NO se guarda

- **Ninguna imagen facial.** Los frames de video se procesan en memoria
  volatil y se descartan al siguiente frame.
- Nombre, edad, genero o cualquier dato personal directo.
- Audio o metadatos identificables del equipo del participante.

Este enfoque es coherente con el principio de **minimizacion de datos** y con
la Seccion 8.5 del protocolo.

## 3. Schema de la tabla

```sql
CREATE TABLE sesiones (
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
```

Ver [sql/schema.sql](../sql/schema.sql) para el script completo con
comentarios e indices.

## 4. Instalacion paso a paso

### 4.1 Descargar PostgreSQL

1. Ir a https://www.postgresql.org/download/windows/
2. Click en **Download the installer** (lleva al sitio de EDB).
3. Descargar la version 15 o superior para Windows x86-64.
4. Ejecutar el instalador.

### 4.2 Durante la instalacion

- **Directorio de instalacion:** dejar el predeterminado.
- **Componentes:** marcar al menos *PostgreSQL Server*, *pgAdmin 4* y
  *Command Line Tools*.
- **Directorio de datos:** dejar el predeterminado.
- **Contrasena del superusuario `postgres`:** elegir una que recuerdes. La
  necesitaras al configurar la app.
- **Puerto:** dejar `5432`.
- **Locale:** dejar el predeterminado o `Spanish, Mexico`.

### 4.3 Verificar la instalacion

Abrir PowerShell y ejecutar:

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -h localhost -c "SELECT version();"
```

(Ajustar el numero `18` segun la version instalada.)

Debe pedir contrasena y luego mostrar la version de PostgreSQL.

## 5. Crear la base de datos del proyecto

```powershell
$env:PGPASSWORD='<tu_contrasena>'
$psql = "C:\Program Files\PostgreSQL\18\bin\psql.exe"

# Crear la base
& $psql -U postgres -h localhost -c "CREATE DATABASE emociones;"

# Aplicar el schema (desde la raiz del proyecto)
& $psql -U postgres -h localhost -d emociones -f sql/schema.sql
```

## 6. Configurar la conexion en la app

Crear el archivo `.env` en la raiz del proyecto (no se sube a git):

```ini
PG_HOST=localhost
PG_PORT=5432
PG_DB=emociones
PG_USER=postgres
PG_PASSWORD=<tu_contrasena>
```

Hay una plantilla en `.env.example` que puedes copiar.

## 7. Usar la app con registro en BD

```powershell
.\.venv\Scripts\Activate.ps1
python app.py --con-db
```

Al iniciar, la UI mostrara en el header (esquina superior derecha) el codigo
pseudoanonimo de la sesion, por ejemplo:

```
BD: sesion a3f9c1e8d2b4
```

Cada 30 predicciones se descargan en lote a la tabla `sesiones`. Al cerrar la
app, los registros pendientes se persisten antes de salir.

## 8. Consultar las sesiones registradas

Desde pgAdmin (interfaz grafica) o desde la linea de comandos:

```powershell
$env:PGPASSWORD='<tu_contrasena>'
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -h localhost -d emociones
```

Una vez en `psql`, ejemplos rapidos:

```sql
SELECT COUNT(*) FROM sesiones;
SELECT emocion, COUNT(*) FROM sesiones GROUP BY emocion;
\q  -- salir
```

Ver [sql/consultas_ejemplo.sql](../sql/consultas_ejemplo.sql) para 10
consultas listas para usar en el reporte de validacion.

## 9. Derechos ARCO y borrado

El [aviso de privacidad](aviso_privacidad.md) garantiza al titular los
derechos de Acceso, Rectificacion, Cancelacion y Oposicion. Para ejecutarlos:

**Cancelacion (borrado de un participante):**
```sql
DELETE FROM sesiones WHERE codigo_anon = '<codigo>';
```

**Borrado total al cerrar el estudio** (Seccion 8.8, principio de finalidad):
```sql
TRUNCATE TABLE sesiones RESTART IDENTITY;
```

## 10. Seguridad adicional recomendada

Para entornos de produccion (no requerido en la fase piloto, pero documentado
para completitud):

- Habilitar cifrado SSL/TLS en la conexion (`ssl=require` en libpq).
- Cifrado de columna para `codigo_anon` con `pgcrypto`.
- Backups automaticos diarios con `pg_dump`.
- Usuario aplicacion separado del superusuario, con permisos minimos:

```sql
CREATE USER app_emociones WITH PASSWORD '...';
GRANT CONNECT ON DATABASE emociones TO app_emociones;
GRANT INSERT, SELECT ON sesiones TO app_emociones;
GRANT USAGE ON SEQUENCE sesiones_id_seq TO app_emociones;
```
