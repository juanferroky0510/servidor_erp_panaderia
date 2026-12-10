from flask import Blueprint, request, jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt, get_jwt_identity
from functools import wraps
from datetime import date, datetime
from decimal import Decimal

from models.MovimientosModel import MovimientosModel
from models.ApiEstatusModel import ApiEstatusModel
from datetime import timedelta

movimientos_bp = Blueprint(
    "movimientos_bp",
    __name__
)


# ==================================================
# RESPUESTAS DE LA API
# ==================================================

def respuesta(ban, msg, datos=None, codigo=200):

    estatus = ApiEstatusModel()

    estatus.set_ban(str(ban))
    estatus.set_msg(msg)
    estatus.set_datos(serializar(datos))

    return jsonify(estatus.to_dict()), codigo


# ==================================================
# SERIALIZAR DATOS
# ==================================================

def serializar(valor):

    if isinstance(valor, datetime):
        return valor.strftime("%Y-%m-%d %H:%M:%S")

    if isinstance(valor, date):
        return valor.isoformat()

    if isinstance(valor, Decimal):
        return str(valor)

    if isinstance(valor, list):
        return [serializar(item) for item in valor]

    if isinstance(valor, dict):
        return {
            clave: serializar(dato)
            for clave, dato in valor.items()
        }

    return valor


# ==================================================
# VALIDAR ACCESO AL MODULO
# ==================================================

def requiere_movimientos(funcion):

    @wraps(funcion)
    def validar(*args, **kwargs):

        verify_jwt_in_request()

        datos_token = get_jwt()

        rol = datos_token.get(
            "rol", ""
        ).strip().lower()

        roles_permitidos = [
            "administrador",
            "almacenista"
        ]

        if rol not in roles_permitidos:

            return respuesta(
                "0",
                "No tienes permisos para acceder a Movimientos.",
                None,
                403
            )

        return funcion(*args, **kwargs)

    return validar


# ==================================================
# BUSCAR MOVIMIENTOS
# ==================================================

@movimientos_bp.route(
    "/api/movimientos/buscar",
    methods=["GET"]
)
@requiere_movimientos
def buscar_movimientos():

    try:

        busqueda = request.args.get(
            "q", ""
        ).strip()

        tipo_movimiento = request.args.get(
            "tipo", ""
        ).strip().upper()

        fecha_inicio = request.args.get(
            "fechaInicio"
        ) or None

        fecha_fin = request.args.get(
            "fechaFin"
        ) or None

        if tipo_movimiento not in (
            "", "ENTRADA", "SALIDA", "MERMA"
        ):

            return respuesta(
                "0",
                "Tipo de movimiento no válido.",
                None,
                400
            )

        try:

            if fecha_inicio:
                fecha_inicio = date.fromisoformat(
                    fecha_inicio
                )

            if fecha_fin:
                fecha_fin = date.fromisoformat(
                    fecha_fin
                )

        except ValueError:

            return respuesta(
                "0",
                "El formato de fecha debe ser AAAA-MM-DD.",
                None,
                400
            )

        if fecha_inicio and fecha_fin:

            if fecha_inicio > fecha_fin:

                return respuesta(
                    "0",
                    "La fecha inicial no puede ser mayor que la fecha final.",
                    None,
                    400
                )

        movimientos = MovimientosModel.buscar_movimientos(
            busqueda,
            tipo_movimiento,
            fecha_inicio,
            fecha_fin
        )

                # Convertir valores timedelta a texto
        for movimiento in movimientos:
            for campo, valor in movimiento.items():
                if isinstance(valor, timedelta):
                    movimiento[campo] = str(valor)

        return respuesta(
            "1",
            "Movimientos consultados correctamente.",
            movimientos
        )

    except Exception as e:

        import traceback
        traceback.print_exc()

        return respuesta(
            "0",
            "Error al consultar los movimientos.",
            None,
            500
        )


# ==================================================
# CONSULTAR PRODUCTOS
# ==================================================

@movimientos_bp.route(
    "/api/movimientos/productos",
    methods=["GET"]
)
def obtener_productos():

    try:
        verify_jwt_in_request()
        rol = get_jwt().get("rol", "").strip().lower()

        if rol not in ["administrador", "almacenista", "panadero"]:
            return respuesta(
                "0",
                "No tienes permisos para consultar productos.",
                None,
                403
            )

        productos = MovimientosModel.obtener_productos()

        return respuesta(
            "1",
            "Productos consultados correctamente.",
            productos
        )

    except Exception:

        return respuesta(
            "0",
            "Error al consultar los productos.",
            None,
            500
        )

# ==================================================
# CONSULTAR PRODUCTO POR ID
# ==================================================

@movimientos_bp.route(
    "/api/movimientos/productos/<int:id_producto>",
    methods=["GET"]
)
@requiere_movimientos
def obtener_producto(id_producto):

    try:

        producto = MovimientosModel.obtener_producto(
            id_producto
        )

        if not producto:

            return respuesta(
                "0",
                "Producto no encontrado.",
                None,
                404
            )

        return respuesta(
            "1",
            "Producto consultado correctamente.",
            producto
        )

    except Exception:

        return respuesta(
            "0",
            "Error al consultar el producto.",
            None,
            500
        )


# ==================================================
# CONSULTAR LOTES
# ==================================================

@movimientos_bp.route(
    "/api/movimientos/lotes",
    methods=["GET"]
)
@requiere_movimientos
def obtener_lotes():

    try:

        lotes = MovimientosModel.obtener_lotes()

        return respuesta(
            "1",
            "Lotes consultados correctamente.",
            lotes
        )

    except Exception:

        return respuesta(
            "0",
            "Error al consultar los lotes.",
            None,
            500
        )


# ==================================================
# REGISTRAR MOVIMIENTO
# ==================================================

@movimientos_bp.route(
    "/api/movimientos/registrar",
    methods=["POST"]
)
@requiere_movimientos
def registrar_movimiento():

    try:

        datos = request.get_json(silent=True)

        if not isinstance(datos, dict):

            return respuesta(
                "0",
                "No se recibieron datos válidos.",
                None,
                400
            )

        tipo_movimiento = str(
            datos.get("tipoMovimiento", "")
        ).strip().upper()

        id_empleado = int(get_jwt_identity())

        # ----------------------------------------------
        # ENTRADA
        # ----------------------------------------------

        if tipo_movimiento == "ENTRADA":

            resultado = MovimientosModel.registrar_entrada(
                datos,
                id_empleado
            )

        # ----------------------------------------------
        # SALIDA FEFO
        # ----------------------------------------------

        elif tipo_movimiento == "SALIDA":

            resultado = MovimientosModel.registrar_salida(
                datos,
                id_empleado
            )

        # ----------------------------------------------
        # MERMA
        # ----------------------------------------------

        elif tipo_movimiento == "MERMA":

            resultado = MovimientosModel.registrar_merma(
                datos,
                id_empleado
            )

        else:

            return respuesta(
                "0",
                "Selecciona un tipo de movimiento válido.",
                None,
                400
            )

        ban = str(resultado.get("ban", "0"))

        mensaje = resultado.get(
            "msg",
            "No se pudo registrar el movimiento."
        )

        return respuesta(
            ban,
            mensaje,
            resultado,
            200 if ban == "1" else 400
        )

    except Exception:

        return respuesta(
            "0",
            "Error al registrar el movimiento.",
            None,
            500
        )