
from config.database import Database


class InventarioModel:

    # ==================================================
    # METODOS AUXILIARES DE BASE DE DATOS
    # ==================================================

    @staticmethod
    def _consultar(sql, parametros=()):
        conexion = None
        cursor = None

        try:
            conexion = Database.conectar()
            cursor = conexion.cursor(dictionary=True)

            cursor.execute(sql, parametros)

            return cursor.fetchall()

        finally:
            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    @staticmethod
    def _ejecutar_procedimiento(nombre, parametros, escritura=False):
        conexion = None
        cursor = None

        try:
            conexion = Database.conectar()
            cursor = conexion.cursor(dictionary=True)

            cursor.callproc(nombre, parametros)

            resultados = []

            for resultado in cursor.stored_results():
                resultados.extend(resultado.fetchall())

            if escritura:
                conexion.commit()

            return resultados

        except Exception:
            if conexion is not None and escritura:
                conexion.rollback()

            raise

        finally:
            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    @staticmethod
    def _resultado_operacion(nombre, parametros):
        resultados = InventarioModel._ejecutar_procedimiento(
            nombre,
            parametros,
            escritura=True
        )

        if resultados:
            return resultados[0]

        return {
            "ban": "0",
            "msg": "El procedimiento no devolvió resultados."
        }

    # ==================================================
    # PRODUCTOS
    # ==================================================

    @staticmethod
    def buscar_productos(busqueda=""):
        return InventarioModel._ejecutar_procedimiento(
            "spBuscarProducto",
            [busqueda]
        )

    @staticmethod
    def obtener_producto(id_producto):
        resultados = InventarioModel._ejecutar_procedimiento(
            "spObtenerProducto",
            [id_producto]
        )

        return resultados[0] if resultados else None

    @staticmethod
    def insertar_producto(datos):
        parametros = [
            datos.get("nombreProducto"),
            datos.get("descripcionProducto"),
            datos.get("tipoProducto"),
            datos.get("stockMinimo"),
            datos.get("costoPromedio"),
            datos.get("precioVenta"),
            datos.get("imagenProducto"),
            datos.get("idUnidadMedida")
        ]

        return InventarioModel._resultado_operacion(
            "spInsertarProducto",
            parametros
        )

    @staticmethod
    def actualizar_producto(datos):
        parametros = [
            datos.get("idProducto"),
            datos.get("nombreProducto"),
            datos.get("descripcionProducto"),
            datos.get("tipoProducto"),
            datos.get("stockMinimo"),
            datos.get("costoPromedio"),
            datos.get("precioVenta"),
            datos.get("imagenProducto"),
            datos.get("idUnidadMedida")
        ]

        return InventarioModel._resultado_operacion(
            "spActualizarProducto",
            parametros
        )

    @staticmethod
    def baja_producto(id_producto):
        return InventarioModel._resultado_operacion(
            "spBajaProducto",
            [id_producto]
        )

    # ==================================================
    # UNIDADES DE MEDIDA
    # ==================================================

    @staticmethod
    def obtener_unidades_medida():
        return InventarioModel._consultar(
            "SELECT * FROM vwRptUnidadesMedida"
        )

    # ==================================================
    # INVENTARIO Y LOTES
    # ==================================================

    @staticmethod
    def obtener_inventario():
        return InventarioModel._consultar(
            "SELECT * FROM vwRptInventario"
        )

    @staticmethod
    def registrar_lote(datos, id_empleado):
        parametros = [
            datos.get("idProducto"),
            datos.get("fechaCaducidad"),
            datos.get("cantidad"),
            datos.get("costoUnitario"),
            id_empleado
        ]

        return InventarioModel._resultado_operacion(
            "spRegistrarLoteInventario",
            parametros
        )

    # ==================================================
    # SALIDAS DE INVENTARIO FEFO
    # ==================================================

    @staticmethod
    def registrar_salida_fefo(datos, id_empleado):
        parametros = [
            datos.get("idProducto"),
            datos.get("cantidad"),
            id_empleado
        ]

        return InventarioModel._resultado_operacion(
            "spRegistrarSalidaFEFO",
            parametros
        )

    # ==================================================
    # MERMAS DE INVENTARIO
    # ==================================================

    @staticmethod
    def registrar_merma(datos, id_empleado):
        parametros = [
            datos.get("idInventario"),
            datos.get("cantidad"),
            datos.get("causaMerma"),
            id_empleado
        ]

        return InventarioModel._resultado_operacion(
            "spRegistrarMermaInventario",
            parametros
        )
