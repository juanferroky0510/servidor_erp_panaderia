from config.database import Database


class ProduccionModel:

    # ==================================================
    # RECETAS
    # ==================================================

    @staticmethod
    def buscar_recetas(busqueda="", estado="TODOS", id_producto=0):
        conexion = None
        cursor = None
        try:
            conexion = Database.conectar()
            cursor = conexion.cursor(dictionary=True)
            cursor.callproc("spBuscarReceta", [busqueda, estado, id_producto])

            recetas = []
            for resultado in cursor.stored_results():
                recetas.extend(resultado.fetchall())
            return recetas
        finally:
            if cursor is not None:
                cursor.close()
            if conexion is not None:
                conexion.close()

    @staticmethod
    def obtener_detalle_receta(id_receta):
        conexion = None
        cursor = None
        try:
            conexion = Database.conectar()
            cursor = conexion.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM vwDetalleReceta WHERE idRecetas = %s",
                (id_receta,)
            )
            return cursor.fetchall()
        finally:
            if cursor is not None:
                cursor.close()
            if conexion is not None:
                conexion.close()

    @staticmethod
    def crear_receta_completa(datos, id_empleado):
        conexion = None
        cursor = None
        try:
            conexion = Database.conectar()
            cursor = conexion.cursor(dictionary=True)

            nombre_receta = datos.get("nombreReceta", "")
            ingredientes = datos.get("ingredientes", [])

            if not ingredientes or not isinstance(ingredientes, list):
                return {"ban": "0", "msg": "Debes agregar al menos un ingrediente a la receta."}

            cursor.callproc("spInsertarReceta", [id_empleado, nombre_receta])
            res_cabecera = None
            for resultado in cursor.stored_results():
                res_cabecera = resultado.fetchone()

            if not res_cabecera or str(res_cabecera.get("ban")) != "1":
                conexion.rollback()
                return res_cabecera or {"ban": "0", "msg": "No se pudo crear la receta."}

            id_receta = res_cabecera["idRecetas"]

            for item in ingredientes:
                id_prod = int(item.get("idProducto", 0))
                cant = float(item.get("cantidadNecesaria", 0))

                cursor.callproc("spGuardarDetalleReceta", [id_empleado, id_receta, id_prod, cant])
                res_det = None
                for resultado in cursor.stored_results():
                    res_det = resultado.fetchone()

                if not res_det or str(res_det.get("ban")) != "1":
                    conexion.rollback()
                    return res_det or {"ban": "0", "msg": "Error al guardar uno de los ingredientes."}

            conexion.commit()
            return {"ban": "1", "msg": "Receta registrada correctamente.", "idRecetas": id_receta}

        except Exception as e:
            if conexion is not None:
                conexion.rollback()
            raise e
        finally:
            if cursor is not None:
                cursor.close()
            if conexion is not None:
                conexion.close()

    @staticmethod
    def actualizar_receta_completa(datos, id_empleado):
        conexion = None
        cursor = None
        try:
            conexion = Database.conectar()
            cursor = conexion.cursor(dictionary=True)

            id_receta = int(datos.get("idRecetas", 0))
            nombre_receta = datos.get("nombreReceta", "")
            estado = str(datos.get("estado", "ACTIVO")).strip().upper()
            ingredientes = datos.get("ingredientes", [])

            cursor.callproc("spActualizarReceta", [id_empleado, id_receta, nombre_receta, estado])
            res_cab = None
            for resultado in cursor.stored_results():
                res_cab = resultado.fetchone()

            if not res_cab or str(res_cab.get("ban")) != "1":
                conexion.rollback()
                return res_cab or {"ban": "0", "msg": "No se pudo actualizar la receta."}

            if isinstance(ingredientes, list) and len(ingredientes) > 0:
                cursor.execute("DELETE FROM detallesReceta WHERE recetas_idRecetas = %s", (id_receta,))
                for item in ingredientes:
                    id_prod = int(item.get("idProducto", 0))
                    cant = float(item.get("cantidadNecesaria", 0))

                    cursor.callproc("spGuardarDetalleReceta", [id_empleado, id_receta, id_prod, cant])
                    res_det = None
                    for resultado in cursor.stored_results():
                        res_det = resultado.fetchone()

                    if not res_det or str(res_det.get("ban")) != "1":
                        conexion.rollback()
                        return res_det or {"ban": "0", "msg": "Error al actualizar ingredientes."}

            conexion.commit()
            return {"ban": "1", "msg": "Receta actualizada correctamente."}

        except Exception as e:
            if conexion is not None:
                conexion.rollback()
            raise e
        finally:
            if cursor is not None:
                cursor.close()
            if conexion is not None:
                conexion.close()

    # ==================================================
    # ÓRDENES DE PRODUCCIÓN
    # ==================================================

    @staticmethod
    def buscar_ordenes(busqueda="", estado="TODOS", dias=0):
        conexion = None
        cursor = None
        try:
            conexion = Database.conectar()
            cursor = conexion.cursor(dictionary=True)
            cursor.callproc("spBuscarOrdenProduccion", [busqueda, estado, dias])

            ordenes = []
            for resultado in cursor.stored_results():
                ordenes.extend(resultado.fetchall())
            return ordenes
        finally:
            if cursor is not None:
                cursor.close()
            if conexion is not None:
                conexion.close()

    @staticmethod
    def crear_orden(datos, id_empleado):
        conexion = None
        cursor = None
        try:
            conexion = Database.conectar()
            cursor = conexion.cursor(dictionary=True)

            id_receta = int(datos.get("idRecetas", 0))
            cantidad_planeada = float(datos.get("cantidadPlaneada", 0))

            cursor.callproc("spCrearOrdenProduccion", [id_empleado, id_receta, cantidad_planeada])
            res = None
            for resultado in cursor.stored_results():
                res = resultado.fetchone()

            if res and str(res.get("ban")) == "1":
                conexion.commit()
            else:
                conexion.rollback()

            return res or {"ban": "0", "msg": "No se pudo crear la orden de producción."}
        except Exception as e:
            if conexion is not None:
                conexion.rollback()
            raise e
        finally:
            if cursor is not None:
                cursor.close()
            if conexion is not None:
                conexion.close()

    @staticmethod
    def actualizar_orden(datos, id_empleado):
        conexion = None
        cursor = None
        try:
            conexion = Database.conectar()
            cursor = conexion.cursor(dictionary=True)

            id_orden = int(datos.get("idOrdenProduccion", 0))
            cantidad_producida = float(datos.get("cantidadProducida", 0))
            estado = str(datos.get("estado", "TERMINADO")).strip().upper()

            cursor.callproc("spActualizarOrdenProduccion", [id_empleado, id_orden, cantidad_producida, estado])
            res = None
            for resultado in cursor.stored_results():
                res = resultado.fetchone()

            if res and str(res.get("ban")) == "1":
                conexion.commit()
            else:
                conexion.rollback()

            return res or {"ban": "0", "msg": "No se pudo actualizar la orden."}
        except Exception as e:
            if conexion is not None:
                conexion.rollback()
            raise e
        finally:
            if cursor is not None:
                cursor.close()
            if conexion is not None:
                conexion.close()