import os
from datetime import timedelta
from flask_jwt_extended import JWTManager

from flask import Flask
from flask_cors import CORS
from controllers.AuthController import auth_bp
from controllers.ProveedoresController import proveedores_bp
from controllers.CapitalHumanoController import capital_humano_bp
from controllers.InventarioController import inventario_bp
from controllers.KardexController import kardex_bp
from controllers.MovimientosController import movimientos_bp
from controllers.ProduccionController import produccion_bp

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, allow_headers="*", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])

@app.after_request
def add_pna_header(response):
    response.headers["Access-Control-Allow-Private-Network"] = "true"
    return response

# Configuración de seguridad JWT (con respaldo por si no está cargada en la terminal)
app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "clave_secreta_panaderia_dev")

# Tiempo de vigencia del token
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=8)

# Inicializar JWT
jwt = JWTManager(app)

# Registrar controladores
app.register_blueprint(auth_bp)
app.register_blueprint(proveedores_bp)
app.register_blueprint(capital_humano_bp)
app.register_blueprint(inventario_bp)
app.register_blueprint(kardex_bp)
app.register_blueprint(movimientos_bp)
app.register_blueprint(produccion_bp)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)