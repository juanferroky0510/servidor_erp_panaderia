from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    verify_jwt_in_request,
    get_jwt,
    get_jwt_identity
)
from functools import wraps
from models.CapitalHumanoModel import CapitalHumanoModel
from models.ApiEstatusModel import ApiEstatusModel

capital_humano_bp = Blueprint("capital_humano_bp", __name__)

# VALIDAR PERMISOS DE ACCESO A CAPITAL HUMANO

def requiere_capital_humano(funcion):

    @wraps(funcion)
    def validar(*args, **kwargs):

        # Verificar que exista un token JWT válido
        verify_jwt_in_request()

        # Obtener el rol almacenado en el token
        datos_token = get_jwt()

        rol = datos_token.get("rol", "").strip().lower()

        # Roles autorizados
        roles_permitidos = [
            "administrador",
            "recursos humanos"
        ]

        # Verificar permisos
        if rol not in roles_permitidos:

            estatus = ApiEstatusModel()

            estatus.set_ban("0")
            estatus.set_msg(
                "No tienes permisos para acceder a Capital Humano."
            )
            estatus.set_datos(None)

            return jsonify(estatus.to_dict()), 403

        # Ejecutar la función si tiene permisos
        return funcion(*args, **kwargs)

    return validar

@capital_humano_bp.route("/api/capital-humano/asistencias/registrar", methods=["POST"])
def registrar_asistencia():

    # Verificar que el empleado tenga un token válido
    verify_jwt_in_request()

    estatus = ApiEstatusModel()
    body = request.get_json(silent=True) or {}

    # Obtener el ID del empleado directamente del token
    id_empleado = int(get_jwt_identity())

    observaciones = body.get("observaciones", "")

    if not id_empleado:
        estatus.set_ban("0")
        estatus.set_msg("El idEmpleado es obligatorio para registrar la asistencia.")
        return jsonify(estatus.to_dict()), 400

    modelo = CapitalHumanoModel()
    respuesta = modelo.registrar_asistencia(id_empleado, observaciones)

    estatus.set_ban(respuesta["ban"])
    estatus.set_msg(respuesta["msg"])
    estatus.set_datos(respuesta["datos"])

    return jsonify(estatus.to_dict()), 200


@capital_humano_bp.route("/api/capital-humano/asistencias/estado/<int:id_empleado>", methods=["GET"])
def estado_asistencia(id_empleado):

    # Verificar que exista un token válido
    verify_jwt_in_request()

    estatus = ApiEstatusModel()

    # Obtener el ID del empleado desde el token
    id_usuario = int(get_jwt_identity())

    # Impedir la consulta de asistencias de otros empleados
    if id_empleado != id_usuario:

        estatus.set_ban("0")
        estatus.set_msg(
            "Solo puedes consultar tu propia asistencia."
        )
        estatus.set_datos(None)

        return jsonify(estatus.to_dict()), 403

    modelo = CapitalHumanoModel()
    respuesta = modelo.estado_asistencia_hoy(id_usuario)

    estatus.set_ban(respuesta["ban"])
    estatus.set_msg(respuesta["msg"])
    estatus.set_datos(respuesta["datos"])

    return jsonify(estatus.to_dict()), 200


@capital_humano_bp.route("/api/capital-humano/asistencias/reporte", methods=["GET"])
@requiere_capital_humano
def reporte_asistencias():
    estatus = ApiEstatusModel()
    # Acepta ?q= (ID o nombre) o ?idEmpleado=
    busqueda = request.args.get("q") or request.args.get("idEmpleado")

    modelo = CapitalHumanoModel()
    respuesta = modelo.listar_asistencias(busqueda=busqueda)

    estatus.set_ban(respuesta["ban"])
    estatus.set_msg(respuesta["msg"])
    estatus.set_datos(respuesta["datos"])

    return jsonify(estatus.to_dict()), 200

# BUSCAR EMPLEADOS

@capital_humano_bp.route("/api/capital-humano/empleados/buscar", methods=["GET"])
@requiere_capital_humano
def buscar_empleados():
    estatus = ApiEstatusModel()

    busqueda = request.args.get("q", "")

    modelo = CapitalHumanoModel()
    respuesta = modelo.buscar_empleados(busqueda)

    estatus.set_ban(respuesta["ban"])
    estatus.set_msg(respuesta["msg"])
    estatus.set_datos(respuesta["datos"])

    return jsonify(estatus.to_dict()), 200


# OBTENER EMPLEADO POR ID

@capital_humano_bp.route("/api/capital-humano/empleados/obtener/<int:id_empleado>", methods=["GET"])
@requiere_capital_humano
def obtener_empleado(id_empleado):
    estatus = ApiEstatusModel()

    modelo = CapitalHumanoModel()
    respuesta = modelo.obtener_empleado(id_empleado)

    estatus.set_ban(respuesta["ban"])
    estatus.set_msg(respuesta["msg"])
    estatus.set_datos(respuesta["datos"])

    return jsonify(estatus.to_dict()), 200

# INSERTAR EMPLEADO

@capital_humano_bp.route("/api/capital-humano/empleados/insertar", methods=["POST"])
@requiere_capital_humano
def insertar_empleado():
    estatus = ApiEstatusModel()
    body = request.get_json(silent=True)

    if not isinstance(body, dict) or not body:
        estatus.set_ban("0")
        estatus.set_msg("Los datos del empleado son obligatorios.")
        return jsonify(estatus.to_dict()), 400

    modelo = CapitalHumanoModel()
    respuesta = modelo.insertar_empleado(body)

    estatus.set_ban(respuesta["ban"])
    estatus.set_msg(respuesta["msg"])
    estatus.set_datos(respuesta["datos"])

    return jsonify(estatus.to_dict()), 200


# ACTUALIZAR EMPLEADO

@capital_humano_bp.route("/api/capital-humano/empleados/actualizar", methods=["PUT"])
@requiere_capital_humano
def actualizar_empleado():
    estatus = ApiEstatusModel()
    body = request.get_json(silent=True)

    if not isinstance(body, dict) or not body:
        estatus.set_ban("0")
        estatus.set_msg("Los datos del empleado son obligatorios.")
        return jsonify(estatus.to_dict()), 400

    if not body.get("idEmpleado"):
        estatus.set_ban("0")
        estatus.set_msg("El idEmpleado es obligatorio.")
        return jsonify(estatus.to_dict()), 400

    modelo = CapitalHumanoModel()
    respuesta = modelo.actualizar_empleado(body)

    estatus.set_ban(respuesta["ban"])
    estatus.set_msg(respuesta["msg"])
    estatus.set_datos(respuesta["datos"])

    return jsonify(estatus.to_dict()), 200

# BAJA LÓGICA DEL EMPLEADO

@capital_humano_bp.route("/api/capital-humano/empleados/baja", methods=["PUT"])
@requiere_capital_humano
def baja_empleado():
    estatus = ApiEstatusModel()
    body = request.get_json(silent=True)

    if not isinstance(body, dict) or not body:
        estatus.set_ban("0")
        estatus.set_msg("Los datos del empleado son obligatorios.")
        return jsonify(estatus.to_dict()), 400

    id_empleado = body.get("idEmpleado")

    if not id_empleado:
        estatus.set_ban("0")
        estatus.set_msg("El idEmpleado es obligatorio.")
        return jsonify(estatus.to_dict()), 400

    modelo = CapitalHumanoModel()
    respuesta = modelo.baja_empleado(id_empleado)

    estatus.set_ban(respuesta["ban"])
    estatus.set_msg(respuesta["msg"])
    estatus.set_datos(respuesta["datos"])

    return jsonify(estatus.to_dict()), 200

# CONSULTAR CATÁLOGO DE PUESTOS

@capital_humano_bp.route("/api/capital-humano/puestos", methods=["GET"])
@requiere_capital_humano
def listar_puestos():
    estatus = ApiEstatusModel()

    modelo = CapitalHumanoModel()
    respuesta = modelo.listar_puestos()

    estatus.set_ban(respuesta["ban"])
    estatus.set_msg(respuesta["msg"])
    estatus.set_datos(respuesta["datos"])

    return jsonify(estatus.to_dict()), 200


# CONSULTAR CATÁLOGO DE TURNOS

@capital_humano_bp.route("/api/capital-humano/turnos", methods=["GET"])
@requiere_capital_humano
def listar_turnos():
    estatus = ApiEstatusModel()

    modelo = CapitalHumanoModel()
    respuesta = modelo.listar_turnos()

    estatus.set_ban(respuesta["ban"])
    estatus.set_msg(respuesta["msg"])
    estatus.set_datos(respuesta["datos"])

    return jsonify(estatus.to_dict()), 200