"""
db_connection.py — versión Railway
====================================
Lee la configuración de la BD desde variables de entorno.
En Railway configuras estas variables en el panel de tu proyecto.
"""

import os
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host":     os.environ.get("DB_HOST",     "localhost"),
    "port":     int(os.environ.get("DB_PORT", "3306")),
    "user":     os.environ.get("DB_USER",     "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "database": os.environ.get("DB_NAME",     "refaccionaria1"),
    "autocommit": False
}


def get_conn():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as e:
        raise RuntimeError(f"No se pudo conectar a MySQL: {e}")


def fetch_all(query, params=None):
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(query, params or ())
        return cur.fetchall()
    finally:
        conn.close()


def fetch_one(query, params=None):
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(query, params or ())
        return cur.fetchone()
    finally:
        conn.close()


def execute(query, params=None, commit=True):
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(query, params or ())
        if commit:
            conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def gen_folio(prefix: str, table: str, col: str = "folio") -> str:
    q = f"SELECT MAX(id) AS mx FROM {table}"
    r = fetch_one(q)
    n = (r["mx"] or 0) + 1 if r else 1
    return f"{prefix}-{n:04d}"
