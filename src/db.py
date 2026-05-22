"""Persistencia en PostgreSQL. Registra solo predicciones disociadas,
nunca imagenes faciales (cumplimiento LGPDPPSO)."""
import os
import uuid
from contextlib import contextmanager

try:
    import psycopg2
    from psycopg2.extras import execute_values
except ImportError:
    psycopg2 = None

from dotenv import load_dotenv

load_dotenv()

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS sesiones (
    id           BIGSERIAL PRIMARY KEY,
    codigo_anon  TEXT NOT NULL,
    ts           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    emocion      TEXT NOT NULL,
    probabilidad REAL NOT NULL,
    fps          REAL
);
CREATE INDEX IF NOT EXISTS ix_sesiones_codigo ON sesiones (codigo_anon);
CREATE INDEX IF NOT EXISTS ix_sesiones_ts ON sesiones (ts);
"""


def _config():
    return dict(
        host=os.getenv("PG_HOST", "localhost"),
        port=int(os.getenv("PG_PORT", "5432")),
        dbname=os.getenv("PG_DB", "emociones"),
        user=os.getenv("PG_USER", "postgres"),
        password=os.getenv("PG_PASSWORD", ""),
    )


@contextmanager
def conectar():
    if psycopg2 is None:
        raise RuntimeError("psycopg2 no esta instalado. Ejecuta: pip install psycopg2-binary")
    conn = psycopg2.connect(**_config())
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def inicializar_schema():
    with conectar() as conn, conn.cursor() as cur:
        cur.execute(SCHEMA_SQL)


def nuevo_codigo_anon():
    return uuid.uuid4().hex[:12]


class RegistradorSesion:
    """Acumula predicciones y las inserta por lotes para no saturar la BD."""

    def __init__(self, codigo_anon, tamano_lote=30):
        self.codigo = codigo_anon
        self.lote = []
        self.tamano_lote = tamano_lote

    def registrar(self, emocion, probabilidad, fps):
        self.lote.append((self.codigo, emocion, float(probabilidad), float(fps)))
        if len(self.lote) >= self.tamano_lote:
            self.descargar()

    def descargar(self):
        if not self.lote:
            return
        try:
            with conectar() as conn, conn.cursor() as cur:
                execute_values(
                    cur,
                    "INSERT INTO sesiones (codigo_anon, emocion, probabilidad, fps) VALUES %s",
                    self.lote,
                )
            self.lote.clear()
        except Exception as e:
            print(f"[db] No se pudo registrar (se ignora para no bloquear UI): {e}")
            self.lote.clear()
