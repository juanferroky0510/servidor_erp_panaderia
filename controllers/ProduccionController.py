from flask import Blueprint, request, jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt, get_jwt_identity
from functools import wraps
from datetime import date, datetime, timedelta
from decimal import Decimal

from models.ProduccionModel import ProduccionModel
from models.ApiEstatusModel import ApiEstatusModel

produccion_bp = Blueprint("produccion_bp", __name__)


def respuesta(ban, msg, datos=None, codigo=200):
    estatus = ApiEstatusModel()
    estatus.set_ban(str(ban))
    estatus.set_msg(msg)
    estatus.set_datos(serializar(datos))
    return jsonify(estatus.to_dict()), codigo


def serializar(valor):
    if isinstance(valor, datetime):
        return valor.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(valor, date):
        return valor.isoformat()
    if isinstance(valor, Decimal):
        return str(valor)
    if isinstance(valor, timedelta):
        return str(valor)
    if isinstance(valor, list):
        return [serializar(item) for item in valor]
    if isinstance(valor, dict):
        return {clave: serializar(dato) for clave, dato in valor.items()}
    return valor


def requiere_produccion(funcion):
    @wraps(funcion)
    def validar(*args, **kwargs):
        verify_jwt_in_request()
        datos_token = get_jwt()
        rol = datos_token.get("rol", "").strip().lower()

        if rol not in ["administrador", "panadero"]:
            return respuesta("0", "No tienes permisos para acceder a Producción.", None, 403)

        return funcion(*args, **kwargs)
    return validar


# ==================================================
# ENDPOINTS DE RECETAS
# ==================================================

@produccion_bp.route("/api/produccion/recetas/buscar", methods=["GET"])
@requiere_produccion
def buscar_recetas():
    try:
        busqueda = request.args.get("q", "").strip()
        estado = request.args.get("estado", "TODOS").strip().upper()
        id_producto = int(request.args.get("idProducto", 0) or 0)

        recetas = ProduccionModel.buscar_recetas(busqueda, estado, id_producto)
        return respuesta("1", "Recetas consultadas correctamente.", recetas)
    except Exception:
        return respuesta("0", "Error al consultar las recetas.", None, 500)


@produccion_bp.route("/api/produccion/recetas/<int:id_receta>/detalle", methods=["GET"])
@requiere_produccion
def detalle_receta(id_receta):
    try:
        detalles = ProduccionModel.obtener_detalle_receta(id_receta)
        return respuesta("1", "Detalle de receta consultado.", detalles)
    except Exception:
        return respuesta("0", "Error al consultar el detalle de la receta.", None, 500)


@produccion_bp.route("/api/produccion/recetas/insertar", methods=["POST"])
@requiere_produccion
def insertar_receta():
    try:
        datos = request.get_json(silent=True) or {}
        id_empleado = int(get_jwt_identity())

        resultado = ProduccionModel.crear_receta_completa(datos, id_empleado)
        ban = str(resultado.get("ban", "0"))
        return respuesta(ban, resultado.get("msg", ""), resultado, 200 if ban == "1" else 400)
    except Exception:
        return respuesta("0", "Error interno al registrar la receta.", None, 500)


@produccion_bp.route("/api/produccion/recetas/actualizar", methods=["PUT"])
@requiere_produccion
def actualizar_receta():
    try:
        datos = request.get_json(silent=True) or {}
        id_empleado = int(get_jwt_identity())

        resultado = ProduccionModel.actualizar_receta_completa(datos, id_empleado)
        ban = str(resultado.get("ban", "0"))
        return respuesta(ban, resultado.get("msg", ""), resultado, 200 if ban == "1" else 400)
    except Exception:
        return respuesta("0", "Error interno al actualizar la receta.", None, 500)


# ==================================================
# ENDPOINTS DE ÓRDENES DE PRODUCCIÓN
# ==================================================

@produccion_bp.route("/api/produccion/ordenes/buscar", methods=["GET"])
@requiere_produccion
def buscar_ordenes():
    try:
        busqueda = request.args.get("q", "").strip()
        estado = request.args.get("estado", "TODOS").strip().upper()
        dias = int(request.args.get("dias", 0) or 0)

        ordenes = ProduccionModel.buscar_ordenes(busqueda, estado, dias)
        return respuesta("1", "Órdenes de producción consultadas.", ordenes)
    except Exception:
        return respuesta("0", "Error al consultar las órdenes de producción.", None, 500)


@produccion_bp.route("/api/produccion/ordenes/insertar", methods=["POST"])
@requiere_produccion
def insertar_orden():
    try:
        datos = request.get_json(silent=True) or {}
        id_empleado = int(get_jwt_identity())

        resultado = ProduccionModel.crear_orden(datos, id_empleado)
        ban = str(resultado.get("ban", "0"))
        return respuesta(ban, resultado.get("msg", ""), resultado, 200 if ban == "1" else 400)
    except Exception:
        return respuesta("0", "Error interno al crear la orden de producción.", None, 500)


@produccion_bp.route("/api/produccion/ordenes/actualizar", methods=["PUT"])
@requiere_produccion
def actualizar_orden():
    try:
        datos = request.get_json(silent=True) or {}
        id_empleado = int(get_jwt_identity())

        resultado = ProduccionModel.actualizar_orden(datos, id_empleado)
        ban = str(resultado.get("ban", "0"))
        return respuesta(ban, resultado.get("msg", ""), resultado, 200 if ban == "1" else 400)
    except Exception:
        return respuesta("0", "Error interno al actualizar la orden de producción.", None, 500)