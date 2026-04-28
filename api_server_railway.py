"""
api_server.py — versión Railway
=================================
API REST de la sucursal desplegada en Railway.
Cada sucursal sube su propia copia con sus propios datos.
"""

import os
from flask import Flask, request, jsonify
from db_connection import fetch_all, fetch_one, execute, gen_folio

app = Flask(__name__)

# Nombre de esta sucursal (configura en Railway como variable de entorno)
SUCURSAL_NOMBRE = os.environ.get("SUCURSAL_NOMBRE", "Sucursal")
SUCURSAL_TIPO   = os.environ.get("SUCURSAL_TIPO",   "SUCURSAL")
API_KEY_PROPIA  = os.environ.get("API_KEY",          "")


def _verificar_key(req):
    """Valida la API Key en el header X-API-Key."""
    if not API_KEY_PROPIA:
        return True  # Sin key configurada = acceso abierto
    key = req.headers.get("X-API-Key", "")
    return key == API_KEY_PROPIA


# ── PING ──────────────────────────────────────────────────────
@app.route("/ping", methods=["GET"])
def ping():
    return jsonify({
        "status":   "ok",
        "sucursal": SUCURSAL_NOMBRE,
        "tipo":     SUCURSAL_TIPO,
    })


# ══════════════════════════════════════════════════════════════
# PRODUCTOS
# ══════════════════════════════════════════════════════════════

@app.route("/api/productos", methods=["GET"])
def get_productos():
    """Ver catálogo completo con stock."""
    if not _verificar_key(request):
        return jsonify({"error": "API Key inválida"}), 401

    rows = fetch_all("""
        SELECT p.id, p.sku, p.nombre, p.categoria, p.marca,
               p.precio_compra, p.precio_venta,
               IFNULL(i.stock, p.stock) AS stock
        FROM productos p
        LEFT JOIN inventario i ON i.producto_id = p.id
        ORDER BY p.nombre
    """)
    return jsonify([{
        "id":           r["id"],
        "sku":          r["sku"],
        "nombre":       r["nombre"],
        "categoria":    r["categoria"] or "",
        "marca":        r["marca"] or "",
        "precio_venta": float(r["precio_venta"]),
        "precio":       float(r["precio_venta"]),
        "stock":        r["stock"],
    } for r in rows])


@app.route("/api/productos/buscar", methods=["GET"])
def buscar_productos():
    """Buscar por nombre, SKU o categoría."""
    if not _verificar_key(request):
        return jsonify({"error": "API Key inválida"}), 401

    q = request.args.get("q", "").strip()
    if not q:
        return jsonify([])

    rows = fetch_all("""
        SELECT p.id, p.sku, p.nombre, p.categoria, p.marca,
               p.precio_venta AS precio,
               IFNULL(i.stock, p.stock) AS stock,
               i.ubicacion
        FROM productos p
        LEFT JOIN inventario i ON i.producto_id = p.id
        WHERE (p.nombre LIKE %s OR p.sku LIKE %s OR p.categoria LIKE %s)
          AND IFNULL(i.stock, p.stock) > 0
        ORDER BY p.nombre
    """, (f"%{q}%", f"%{q}%", f"%{q}%"))

    return jsonify([{
        **r,
        "precio":    float(r["precio"]),
        "ubicacion": r.get("ubicacion") or "",
    } for r in rows])


# ══════════════════════════════════════════════════════════════
# INVENTARIO
# ══════════════════════════════════════════════════════════════

@app.route("/inventario/buscar", methods=["GET"])
def buscar_inventario():
    if not _verificar_key(request):
        return jsonify({"error": "API Key inválida"}), 401

    termino = request.args.get("q", "").strip()
    if not termino:
        return jsonify({"resultados": []})

    rows = fetch_all("""
        SELECT p.id, p.sku, p.nombre, p.categoria,
               IFNULL(i.stock, 0) AS stock, i.ubicacion
        FROM inventario i JOIN productos p ON p.id = i.producto_id
        WHERE (p.nombre LIKE %s OR p.sku LIKE %s) AND i.stock > 0
        ORDER BY p.nombre
    """, (f"%{termino}%", f"%{termino}%"))

    return jsonify({
        "sucursal":  SUCURSAL_NOMBRE,
        "resultados": [{**r, "ubicacion": r.get("ubicacion") or ""} for r in rows]
    })


@app.route("/inventario/verificar_lista", methods=["POST"])
def verificar_lista():
    if not _verificar_key(request):
        return jsonify({"error": "API Key inválida"}), 401

    data = request.get_json()
    if not data or "productos" not in data:
        return jsonify({"error": "JSON requerido"}), 400

    disponibles, no_disponibles = [], []
    for item in data["productos"]:
        pid  = item.get("producto_id")
        cant = item.get("cantidad", 1)
        inv  = fetch_one("""
            SELECT i.stock, p.nombre, p.sku FROM inventario i
            JOIN productos p ON p.id = i.producto_id
            WHERE i.producto_id = %s
        """, (pid,))
        e = {
            "producto_id":         pid,
            "nombre":              inv["nombre"] if inv else f"ID {pid}",
            "sku":                 inv["sku"]    if inv else "?",
            "stock":               inv["stock"]  if inv else 0,
            "cantidad_solicitada": cant,
        }
        (disponibles if inv and inv["stock"] >= cant else no_disponibles).append(e)

    return jsonify({
        "sucursal":          SUCURSAL_NOMBRE,
        "tiene_todo":        not no_disponibles,
        "disponibles":       disponibles,
        "no_disponibles":    no_disponibles,
        "total_solicitados": len(data["productos"]),
        "total_disponibles": len(disponibles),
    })


@app.route("/inventario/stock/<int:producto_id>", methods=["GET"])
def stock_producto(producto_id):
    if not _verificar_key(request):
        return jsonify({"error": "API Key inválida"}), 401

    inv = fetch_one("""
        SELECT p.id, p.sku, p.nombre, i.stock, i.ubicacion
        FROM inventario i JOIN productos p ON p.id = i.producto_id
        WHERE i.producto_id = %s
    """, (producto_id,))

    if not inv:
        return jsonify({"stock": 0, "disponible": False})
    return jsonify({
        "producto_id": inv["id"],
        "sku":         inv["sku"],
        "nombre":      inv["nombre"],
        "stock":       inv["stock"],
        "disponible":  inv["stock"] > 0,
        "ubicacion":   inv.get("ubicacion") or "",
    })


# ══════════════════════════════════════════════════════════════
# PEDIDOS RECIBIDOS
# ══════════════════════════════════════════════════════════════

@app.route("/api/pedidos", methods=["GET"])
def get_pedidos():
    if not _verificar_key(request):
        return jsonify({"error": "API Key inválida"}), 401

    _ensure_tables()
    rows = fetch_all(
        "SELECT id, folio, fecha, sucursal_origen, notas, estado "
        "FROM pedidos_recibidos ORDER BY id DESC")
    return jsonify([{
        "id":       r["id"],
        "folio":    r["folio"],
        "fecha":    str(r["fecha"]),
        "sucursal": r["sucursal_origen"],
        "notas":    r["notas"] or "",
        "estado":   r["estado"],
    } for r in rows])


@app.route("/api/pedidos/crear", methods=["POST"])
def crear_pedido():
    """
    Recibe un pedido de otra sucursal.
    Body: {
      "sucursal": "Nombre de quien pide",
      "notas": "...",
      "productos": [{"sku": "X", "cantidad": 2}]
    }
    """
    if not _verificar_key(request):
        return jsonify({"error": "API Key inválida"}), 401

    _ensure_tables()
    data = request.get_json()
    if not data:
        return jsonify({"error": "JSON requerido"}), 400

    sucursal  = data.get("sucursal", "Desconocida")
    notas     = data.get("notas", "")
    productos = data.get("productos", [])

    if not productos:
        return jsonify({"error": "Se requiere al menos un producto"}), 400

    folio     = gen_folio("PED", "pedidos_recibidos")
    pedido_id = execute("""
        INSERT INTO pedidos_recibidos
          (folio, sucursal_origen, notas, estado, fecha)
        VALUES (%s, %s, %s, 'PENDIENTE', NOW())
    """, (folio, sucursal, notas))

    for prod in productos:
        sku      = prod.get("sku", "")
        cantidad = prod.get("cantidad", 1)
        p        = fetch_one(
            "SELECT id, nombre FROM productos WHERE sku=%s", (sku,))
        nombre  = p["nombre"] if p else sku
        prod_id = p["id"]     if p else None
        execute("""
            INSERT INTO pedidos_recibidos_detalle
              (pedido_id, sku, nombre, cantidad, producto_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (pedido_id, sku, nombre, cantidad, prod_id))

    return jsonify({
        "ok":      True,
        "folio":   folio,
        "id":      pedido_id,
        "mensaje": f"Pedido recibido de {sucursal}. {len(productos)} producto(s).",
    }), 201


@app.route("/api/pedidos/detalle", methods=["GET"])
def detalle_pedido():
    if not _verificar_key(request):
        return jsonify({"error": "API Key inválida"}), 401

    _ensure_tables()
    pid   = request.args.get("id")
    folio = request.args.get("folio")

    pedido = fetch_one(
        "SELECT * FROM pedidos_recibidos WHERE id=%s", (pid,)) if pid \
        else fetch_one(
        "SELECT * FROM pedidos_recibidos WHERE folio=%s", (folio,)) if folio \
        else None

    if not pedido:
        return jsonify({"error": "No encontrado"}), 404

    detalle = fetch_all(
        "SELECT sku, nombre, cantidad FROM pedidos_recibidos_detalle "
        "WHERE pedido_id=%s", (pedido["id"],))

    return jsonify({
        "id":        pedido["id"],
        "folio":     pedido["folio"],
        "fecha":     str(pedido["fecha"]),
        "sucursal":  pedido["sucursal_origen"],
        "notas":     pedido["notas"] or "",
        "estado":    pedido["estado"],
        "productos": list(detalle),
    })


def _ensure_tables():
    try:
        execute("""CREATE TABLE IF NOT EXISTS pedidos_recibidos (
            id              INT AUTO_INCREMENT PRIMARY KEY,
            folio           VARCHAR(50) NOT NULL UNIQUE,
            fecha           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            sucursal_origen VARCHAR(150) NOT NULL,
            notas           VARCHAR(300) DEFAULT NULL,
            estado          ENUM('PENDIENTE','PROCESADO','CANCELADO')
                            NOT NULL DEFAULT 'PENDIENTE'
        )""")
        execute("""CREATE TABLE IF NOT EXISTS pedidos_recibidos_detalle (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            pedido_id   INT NOT NULL,
            sku         VARCHAR(40)  DEFAULT NULL,
            nombre      VARCHAR(150) DEFAULT NULL,
            cantidad    INT NOT NULL DEFAULT 1,
            producto_id INT DEFAULT NULL
        )""")
    except Exception:
        pass


if __name__ == "__main__":
    _ensure_tables()
    port = int(os.environ.get("PORT", 5000))
    print(f"\n{'='*55}")
    print(f"  API {SUCURSAL_NOMBRE} — puerto {port}")
    print(f"\n  Endpoints:")
    print(f"  GET  /ping")
    print(f"  GET  /api/productos")
    print(f"  GET  /api/productos/buscar?q=nombre")
    print(f"  POST /api/pedidos/crear")
    print(f"  GET  /api/pedidos")
    print(f"  GET  /api/pedidos/detalle?id=1")
    print(f"  GET  /inventario/buscar?q=nombre")
    print(f"{'='*55}\n")
    app.run(host="0.0.0.0", port=port, debug=False)
