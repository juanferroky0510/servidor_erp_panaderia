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


app = Flask(__name__)
CORS(app)  # Permite peticiones desde tus futuros archivos HTML/JS
# Configuración de seguridad JWT
app.config["JWT_SECRET_KEY"] = os.environ["JWT_SECRET_KEY"]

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

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

    