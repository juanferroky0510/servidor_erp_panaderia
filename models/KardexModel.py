
from config.database import Database


class KardexModel:

    # ==================================================
    # BUSCAR MOVIMIENTOS DEL KARDEX
    # ==================================================

    @staticmethod
    def buscar_kardex(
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
                "spBuscarKardex",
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
