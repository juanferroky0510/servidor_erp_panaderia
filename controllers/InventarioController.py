
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import (
    verify_jwt_in_request,
    get_jwt,
    get_jwt_identity
)
from functools import wraps

from models.InventarioModel import InventarioModel
from models.ApiEstatusModel import ApiEstatusModel


inventario_bp = Blueprint("inventario_bp", __name__)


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
# AUTORIZACION DEL MODULO
# ==================================================

def requiere_inventario(funcion):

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
                "No tienes permisos para acceder a Inventario.",
                codigo=403
            )

        return funcion(*args, **kwargs)

    return validar


# ==================================================
# MANEJO DE ERRORES
# ==================================================

def controlar_errores(funcion):

    @wraps(funcion)
    def ejecutar(*args, **kwargs):

        try:
            return funcion(*args, **kwargs)

        except Exception:
            current_app.logger.exception(
                "Error en el modulo de Inventario"
            )

            return respuesta(
                "0",
                "Ocurrió un error interno en Inventario.",
                codigo=500
            )

    return ejecutar


# ==================================================
# VALIDACION DE CAMPOS
# ==================================================

def validar_campos(datos, campos):

    if not isinstance(datos, dict):
        return ["Cuerpo JSON inválido"]

    return [
        campo for campo in campos
        if campo not in datos
        or datos[campo] is None
        or (
            isinstance(datos[campo], str)
            and not datos[campo].strip()
        )
    ]


# ==================================================
# PROCESAR RESULTADOS DE PROCEDIMIENTOS
# ==================================================

def procesar_resultado(resultado):

    ban = str(resultado.get("ban", "0"))

    msg = resultado.get(
        "msg",
        "No se obtuvo una respuesta válida."
    )

    datos = {
        clave: valor
        for clave, valor in resultado.items()
        if clave not in ["ban", "msg"]
    }

    return respuesta(
        ban,
        msg,
        datos if datos else None,
        200 if ban == "1" else 400
    )


# ==================================================
# BUSCAR PRODUCTOS
# ==================================================

@inventario_bp.route(
    "/api/inventario/productos/buscar",
    methods=["GET"]
)
@requiere_inventario
@controlar_errores
def buscar_productos():

    busqueda = request.args.get("q", "").strip()

    productos = InventarioModel.buscar_productos(
        busqueda
    )

    return respuesta(
        "1",
        "Productos consultados correctamente.",
        productos
    )


# ==================================================
# OBTENER PRODUCTO POR ID
# ==================================================

@inventario_bp.route(
    "/api/inventario/productos/obtener/<int:id_producto>",
    methods=["GET"]
)
@requiere_inventario
@controlar_errores
def obtener_producto(id_producto):

    producto = InventarioModel.obtener_producto(
        id_producto
    )

    if producto is None:
        return respuesta(
            "0",
            "El producto no existe.",
            codigo=404
        )

    return respuesta(
        "1",
        "Producto consultado correctamente.",
        producto
    )


# ==================================================
# INSERTAR PRODUCTO
# ==================================================

@inventario_bp.route(
    "/api/inventario/productos/insertar",
    methods=["POST"]
)
@requiere_inventario
@controlar_errores
def insertar_producto():

    datos = request.get_json(silent=True)

    campos = [
        "nombreProducto",
        "tipoProducto",
        "stockMinimo",
        "costoPromedio",
        "precioVenta",
        "idUnidadMedida"
    ]

    faltantes = validar_campos(datos, campos)

    if faltantes:
        return respuesta(
            "0",
            "Campos requeridos: " + ", ".join(faltantes),
            codigo=400
        )

    resultado = InventarioModel.insertar_producto(
        datos
    )

    return procesar_resultado(resultado)


# ==================================================
# ACTUALIZAR PRODUCTO
# ==================================================

@inventario_bp.route(
    "/api/inventario/productos/actualizar",
    methods=["PUT"]
)
@requiere_inventario
@controlar_errores
def actualizar_producto():

    datos = request.get_json(silent=True)

    campos = [
        "idProducto",
        "nombreProducto",
        "tipoProducto",
        "stockMinimo",
        "costoPromedio",
        "precioVenta",
        "idUnidadMedida"
    ]

    faltantes = validar_campos(datos, campos)

    if faltantes:
        return respuesta(
            "0",
            "Campos requeridos: " + ", ".join(faltantes),
            codigo=400
        )

    resultado = InventarioModel.actualizar_producto(
        datos
    )

    return procesar_resultado(resultado)


# ==================================================
# BAJA LOGICA DE PRODUCTO
# ==================================================

@inventario_bp.route(
    "/api/inventario/productos/baja",
    methods=["PUT"]
)
@requiere_inventario
@controlar_errores
def baja_producto():

    datos = request.get_json(silent=True)

    faltantes = validar_campos(
        datos,
        ["idProducto"]
    )

    if faltantes:
        return respuesta(
            "0",
            "Debes proporcionar el idProducto.",
            codigo=400
        )

    resultado = InventarioModel.baja_producto(
        datos["idProducto"]
    )

    return procesar_resultado(resultado)


# ==================================================
# CONSULTAR UNIDADES DE MEDIDA
# ==================================================

@inventario_bp.route(
    "/api/inventario/unidades-medida",
    methods=["GET"]
)
@requiere_inventario
@controlar_errores
def obtener_unidades_medida():

    unidades = InventarioModel.obtener_unidades_medida()

    return respuesta(
        "1",
        "Unidades de medida consultadas correctamente.",
        unidades
    )


# ==================================================
# CONSULTAR INVENTARIO Y LOTES
# ==================================================

@inventario_bp.route(
    "/api/inventario/lotes",
    methods=["GET"]
)
@requiere_inventario
@controlar_errores
def obtener_inventario():

    inventario = InventarioModel.obtener_inventario()

    return respuesta(
        "1",
        "Inventario consultado correctamente.",
        inventario
    )


# ==================================================
# REGISTRAR LOTE DE INVENTARIO
# ==================================================

@inventario_bp.route(
    "/api/inventario/lotes/registrar",
    methods=["POST"]
)
@requiere_inventario
@controlar_errores
def registrar_lote():

    datos = request.get_json(silent=True)

    campos = [
        "idProducto",
        "cantidad",
        "costoUnitario"
    ]

    faltantes = validar_campos(datos, campos)

    if faltantes:
        return respuesta(
            "0",
            "Campos requeridos: " + ", ".join(faltantes),
            codigo=400
        )

    id_empleado = int(get_jwt_identity())

    resultado = InventarioModel.registrar_lote(
        datos,
        id_empleado
    )

    return procesar_resultado(resultado)


# ==================================================
# REGISTRAR SALIDA FEFO
# ==================================================

@inventario_bp.route(
    "/api/inventario/salidas/registrar",
    methods=["POST"]
)
@requiere_inventario
@controlar_errores
def registrar_salida_fefo():

    datos = request.get_json(silent=True)

    campos = [
        "idProducto",
        "cantidad"
    ]

    faltantes = validar_campos(datos, campos)

    if faltantes:
        return respuesta(
            "0",
            "Campos requeridos: " + ", ".join(faltantes),
            codigo=400
        )

    id_empleado = int(get_jwt_identity())

    resultado = InventarioModel.registrar_salida_fefo(
        datos,
        id_empleado
    )

    return procesar_resultado(resultado)


# ==================================================
# REGISTRAR MERMA
# ==================================================

@inventario_bp.route(
    "/api/inventario/mermas/registrar",
    methods=["POST"]
)
@requiere_inventario
@controlar_errores
def registrar_merma():

    datos = request.get_json(silent=True)

    campos = [
        "idInventario",
        "cantidad",
        "causaMerma"
    ]

    faltantes = validar_campos(datos, campos)

    if faltantes:
        return respuesta(
            "0",
            "Campos requeridos: " + ", ".join(faltantes),
            codigo=400
        )

    id_empleado = int(get_jwt_identity())

    resultado = InventarioModel.registrar_merma(
        datos,
        id_empleado
    )

    return procesar_resultado(resultado)
