from config.database import Database
from models.InventarioModel import InventarioModel


class MovimientosModel:

    # ==================================================
    # CONSULTAR HISTORIAL DE MOVIMIENTOS
    # ==================================================

    @staticmethod
    def buscar_movimientos(
        busqueda="",
        tipo_movimiento="",
        fecha_inicio=None,
        fecha_fin=None
    ):

        conexion = None
        cursor = None

        try:

            conexion = Database.conectar()

            cursor = conexion.cursor(dictionary=True)

            parametros = [
                busqueda,
                tipo_movimiento,
                fecha_inicio,
                fecha_fin
            ]

            cursor.callproc(
                "spBuscarMovimientos",
                parametros
            )

            movimientos = []

            for resultado in cursor.stored_results():
                movimientos.extend(resultado.fetchall())

            return movimientos

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ==================================================
    # CONSULTAR PRODUCTOS
    # ==================================================

    @staticmethod
    def obtener_productos():

        return InventarioModel.buscar_productos("")

    # ==================================================
    # CONSULTAR INFORMACION DE UN PRODUCTO
    # ==================================================

    @staticmethod
    def obtener_producto(id_producto):

        return InventarioModel.obtener_producto(
            id_producto
        )

    # ==================================================
    # CONSULTAR LOTES DE INVENTARIO
    # ==================================================

    @staticmethod
    def obtener_lotes():

        return InventarioModel.obtener_inventario()

    # ==================================================
    # REGISTRAR ENTRADA
    # ==================================================

    @staticmethod
    def registrar_entrada(datos, id_empleado):

        return InventarioModel.registrar_lote(
            datos,
            id_empleado
        )

    # ==================================================
    # REGISTRAR SALIDA FEFO
    # ==================================================

    @staticmethod
    def registrar_salida(datos, id_empleado):

        return InventarioModel.registrar_salida_fefo(
            datos,
            id_empleado
        )

    # ==================================================
    # REGISTRAR MERMA
    # ==================================================

    @staticmethod
    def registrar_merma(datos, id_empleado):

        return InventarioModel.registrar_merma(
            datos,
            id_empleado
        )