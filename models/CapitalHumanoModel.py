from config.database import Database
from datetime import date, datetime, time, timedelta
from decimal import Decimal

class CapitalHumanoModel:
       
    # MÉTODO AUXILIAR: CONVERTIR DATOS A JSON

    def convertir_datos(self, datos):

        if isinstance(datos, list):
            return [
                self.convertir_datos(elemento)
                for elemento in datos
            ]

        if isinstance(datos, dict):
            return {
                clave: self.convertir_datos(valor)
                for clave, valor in datos.items()
            }

        if isinstance(datos, datetime):
            return datos.strftime("%Y-%m-%d %H:%M:%S")

        if isinstance(datos, date):
            return datos.strftime("%Y-%m-%d")

        if isinstance(datos, time):
            return datos.strftime("%H:%M:%S")

        if isinstance(datos, timedelta):
            return str(datos)

        if isinstance(datos, Decimal):
            return str(datos)

        return datos

      
    # MÉTODO AUXILIAR: EJECUTAR PROCEDIMIENTOS

    def ejecutar_procedimiento(
        self,
        procedimiento,
        parametros,
        modificar=False,
        multiple=False
    ):

        conexion = None
        cursor = None

        try:
            conexion = Database.conectar()

            if not conexion:
                return {
                    "ban": "-1",
                    "msg": "No se pudo conectar a la base de datos.",
                    "datos": [] if multiple else None
                }

            cursor = conexion.cursor(dictionary=True)

            cursor.callproc(procedimiento, parametros)

            registros = []

            for resultado in cursor.stored_results():
                registros.extend(resultado.fetchall())

            if multiple:
                return {
                    "ban": "1",
                    "msg": f"Se encontraron {len(registros)} registros.",
                    "datos": self.convertir_datos(registros)
                }

            if not registros:

                if modificar:
                    conexion.rollback()

                return {
                    "ban": "0",
                    "msg": "No se encontró información.",
                    "datos": None
                }

            resultado = registros[0]

            if "ban" in resultado:

                ban = str(resultado.pop("ban"))
                msg = resultado.pop("msg", "Operación realizada.")

                if modificar:
                    if ban == "1":
                        conexion.commit()
                    else:
                        conexion.rollback()

                return {
                    "ban": ban,
                    "msg": msg,
                    "datos": (
                        self.convertir_datos(resultado)
                        if ban == "1" and resultado
                        else None
                    )
                }

            if modificar:
                conexion.commit()

            return {
                "ban": "1",
                "msg": "Consulta realizada correctamente.",
                "datos": self.convertir_datos(resultado)
            }

        except Exception as e:

            if conexion and modificar:
                conexion.rollback()

            print(f"Error en {procedimiento}: {e}")

            return {
                "ban": "-1",
                "msg": "Ocurrió un error al realizar la operación.",
                "datos": [] if multiple else None
            }

        finally:

            if cursor:
                cursor.close()

            if conexion:
                conexion.close()

                    
    # MÉTODO AUXILIAR: CONSULTAR VISTAS

    def consultar_vista(self, sql, parametros=()):

        conexion = None
        cursor = None

        try:
            conexion = Database.conectar()

            if not conexion:
                return {
                    "ban": "-1",
                    "msg": "No se pudo conectar a la base de datos.",
                    "datos": []
                }

            cursor = conexion.cursor(dictionary=True)

            cursor.execute(sql, parametros)

            registros = cursor.fetchall()

            return {
                "ban": "1",
                "msg": f"Se encontraron {len(registros)} registros.",
                "datos": self.convertir_datos(registros)
            }

        except Exception as e:

            print(f"Error al consultar vista: {e}")

            return {
                "ban": "-1",
                "msg": "Ocurrió un error al consultar la información.",
                "datos": []
            }

        finally:

            if cursor:
                cursor.close()

            if conexion:
                conexion.close()
    
    def registrar_asistencia(self, id_empleado, observaciones=""):
        conexion = Database.conectar()
        if not conexion:
            return {"ban": "-1", "msg": "No se pudo conectar a la base de datos.", "datos": None}

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.callproc("spRegistrarAsistencia", [id_empleado, observaciones])

            resultado = None
            for result in cursor.stored_results():
                resultado = result.fetchone()

            conexion.commit()

            if resultado and resultado.get("ban") == "1":
                ban = resultado.pop("ban")
                msg = resultado.pop("msg", "Asistencia registrada correctamente.")
                return {"ban": ban, "msg": msg, "datos": self.convertir_datos(resultado)}
            elif resultado:
                return {
                    "ban": resultado.get("ban", "0"),
                    "msg": resultado.get("msg", "No se pudo registrar la asistencia."),
                    "datos": None
                }
            else:
                return {"ban": "0", "msg": "No se obtuvo respuesta del servidor.", "datos": None}

        except Exception as e:
            if conexion:
                conexion.rollback()
            return {"ban": "-1", "msg": f"Error al registrar asistencia: {str(e)}", "datos": None}
        finally:
            if cursor:
                cursor.close()
            conexion.close()

    def estado_asistencia_hoy(self, id_empleado):
        conexion = Database.conectar()
        if not conexion:
            return {"ban": "-1", "msg": "No se pudo conectar a la base de datos.", "datos": None}

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.callproc("spEstadoAsistenciaHoy", [id_empleado])

            resultado = None
            for result in cursor.stored_results():
                resultado = result.fetchone()

            if resultado and resultado.get("ban") == "1":
                ban = resultado.pop("ban")
                msg = resultado.pop("msg", "Consulta realizada.")
                return {"ban": ban, "msg": msg, "datos": self.convertir_datos(resultado)}
            elif resultado:
                return {
                    "ban": resultado.get("ban", "0"),
                    "msg": resultado.get("msg", "No se pudo consultar el estado."),
                    "datos": None
                }
            else:
                return {"ban": "0", "msg": "Sin información disponible.", "datos": None}

        except Exception as e:
            return {"ban": "-1", "msg": f"Error al consultar estado de asistencia: {str(e)}", "datos": None}
        finally:
            if cursor:
                cursor.close()
            conexion.close()

    def listar_asistencias(self, busqueda=None):
        conexion = Database.conectar()
        if not conexion:
            return {"ban": "-1", "msg": "No se pudo conectar a la base de datos.", "datos": []}

        cursor = None
        try:
            cursor = conexion.cursor(dictionary=True)
            texto = str(busqueda).strip() if busqueda is not None else ""

            if texto:
                sql = """
                    SELECT * FROM vwRptAsistencias
                    WHERE CAST(idEmpleado AS CHAR) = %s
                       OR nombreCompleto LIKE %s
                """
                cursor.execute(sql, (texto, f"%{texto}%"))
            else:
                cursor.execute("SELECT * FROM vwRptAsistencias")

            registros = cursor.fetchall()
            return {
                "ban": "1",
                "msg": f"Se encontraron {len(registros)} registros de asistencia.",
                "datos": self.convertir_datos(registros)
            }

        except Exception as e:
            return {"ban": "-1", "msg": f"Error al consultar el historial de asistencias: {str(e)}", "datos": []}
        finally:
            if cursor:
                cursor.close()
            conexion.close()

    # BUSCAR EMPLEADOS

    def buscar_empleados(self, busqueda=""):
        return self.ejecutar_procedimiento(
            "spBuscarEmpleado",
            [busqueda],
            multiple=True
        )

    # OBTENER EMPLEADO POR ID

    def obtener_empleado(self, id_empleado):
        return self.ejecutar_procedimiento(
            "spObtenerEmpleado",
            [id_empleado]
        )

        # INSERTAR EMPLEADO

    def insertar_empleado(self, datos):

        parametros = [
            datos.get("nombreEmpleado"),
            datos.get("apellidoPaterno"),
            datos.get("apellidoMaterno"),
            datos.get("correoEmpleado"),
            datos.get("contrasena"),
            datos.get("telefonoEmpleado"),
            datos.get("fechaContratacion"),
            datos.get("salario"),
            datos.get("idPuesto"),
            datos.get("idTurno")
        ]

        return self.ejecutar_procedimiento(
            "spInsertarEmpleado",
            parametros,
            modificar=True
        )
 # ACTUALIZAR EMPLEADO

    def actualizar_empleado(self, datos):

        parametros = [
            datos.get("idEmpleado"),
            datos.get("nombreEmpleado"),
            datos.get("apellidoPaterno"),
            datos.get("apellidoMaterno"),
            datos.get("correoEmpleado"),
            datos.get("telefonoEmpleado"),
            datos.get("fechaContratacion"),
            datos.get("salario"),
            datos.get("idPuesto"),
            datos.get("idTurno")
        ]

        return self.ejecutar_procedimiento(
            "spActualizarEmpleado",
            parametros,
            modificar=True
        )

        # BAJA LÓGICA DEL EMPLEADO

    def baja_empleado(self, id_empleado):

        return self.ejecutar_procedimiento(
            "spBajaEmpleado",
            [id_empleado],
            modificar=True
        )

        # CONSULTAR CATÁLOGO DE PUESTOS

    def listar_puestos(self):

        return self.consultar_vista(
            "SELECT * FROM vwRptPuestos ORDER BY nombrePuesto"
        )

        # CONSULTAR CATÁLOGO DE TURNOS

    def listar_turnos(self):

        return self.consultar_vista(
            "SELECT * FROM vwRptTurnos ORDER BY horaInicio"
        )