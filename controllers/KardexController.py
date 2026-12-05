
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import verify_jwt_in_request, get_jwt
from functools import wraps
from datetime import date, datetime, timedelta

from models.KardexModel import KardexModel
from models.ApiEstatusModel import ApiEstatusModel


kardex_bp = Blueprint("kardex_bp", __name__)


# ==================================================
# RESPUESTAS DE LA API
# ==================================================

def respuesta(ban, msg, datos=None, codigo=200):

    estatus = ApiEstatusModel()

    estatus.set_ban(str(ban))
    estatus.set_msg(msg)
    estatus.set_datos(datos)

    return jsonify(estatus.to_dict()), codigo


# ==================================================
# AUTORIZACION DEL MODULO KARDEX
# ==================================================

def requiere_kardex(funcion):

    @wraps(funcion)
    def validar(*args, **kwargs):

        verify_jwt_in_request()

        datos_token = get_jwt()

        rol = datos_token.get(
            "rol", ""
        ).strip().lower()

        roles_permitidos = [
            "administrador",
            "recursos humanos"
        ]

        if rol not in roles_permitidos:

            return respuesta(
                "0",
                "No tienes permisos para acceder a Kardex.",
                codigo=403
            )

        return funcion(*args, **kwargs)

    return validar


# ==================================================
# BUSCAR MOVIMIENTOS DEL KARDEX
# ==================================================

@kardex_bp.route(
    "/api/kardex/buscar",
    methods=["GET"]
)
@requiere_kardex
def buscar_kardex():

    try:

        busqueda = request.args.get(
            "q", ""
        ).strip()

        tipo_movimiento = request.args.get(
            "tipoMovimiento", ""
        ).strip().upper()

        fecha_inicio = request.args.get(
            "fechaInicio", ""
        ).strip() or None

        fecha_fin = request.args.get(
            "fechaFin", ""
        ).strip() or None

        # ==========================================
        # VALIDAR TIPO DE MOVIMIENTO
        # ==========================================

        tipos_permitidos = [
            "",
            "ENTRADA",
            "SALIDA",
            "MERMA"
        ]

        if tipo_movimiento not in tipos_permitidos:

            return respuesta(
                "0",
                "El tipo de movimiento no es válido.",
                codigo=400
            )

        # ==========================================
        # VALIDAR FECHAS
        # ==========================================

        try:

            inicio = (
                date.fromisoformat(fecha_inicio)
                if fecha_inicio else None
            )

            fin = (
                date.fromisoformat(fecha_fin)
                if fecha_fin else None
            )

        except ValueError:

            return respuesta(
                "0",
                "Las fechas deben tener un formato válido.",
                codigo=400
            )

        if inicio and fin and inicio > fin:

            return respuesta(
                "0",
                "La fecha inicial no puede ser mayor que la fecha final.",
                codigo=400
            )

        # ==========================================
        # CONSULTAR MODELO
        # ==========================================

        movimientos = KardexModel.buscar_kardex(
            busqueda,
            tipo_movimiento,
            inicio,
            fin
        )

        # ==========================================
        # CONVERTIR FECHAS Y HORAS A FORMATO JSON
        # ==========================================

        for movimiento in movimientos:

            for campo, valor in movimiento.items():

                if isinstance(valor, timedelta):

                    movimiento[campo] = str(valor)

                elif isinstance(valor, datetime):

                    movimiento[campo] = valor.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )

                elif isinstance(valor, date):

                    movimiento[campo] = valor.isoformat()

        # ==========================================
        # DEVOLVER RESPUESTA
        # ==========================================

        return respuesta(
            "1",
            "Movimientos consultados correctamente.",
            movimientos
        )

    except Exception:

        current_app.logger.exception(
            "Error al consultar el Kardex"
        )

        return respuesta(
            "0",
            "Ocurrió un error interno al consultar el Kardex.",
            codigo=500
        )
