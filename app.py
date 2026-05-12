import sys
import os

# Додаємо кореневу папку до шляху пошуку модулів
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask

from database.db import db
from controllers.controllers import auth_bp, shop_bp


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates")
    app.secret_key = "veloshop-secret-key-2024"

    # SQLite БД у папці проекту
    db_path = os.path.join(os.path.dirname(__file__), "database", "veloshop.db")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    # Реєстрація Blueprint-ів (Controller шар)
    app.register_blueprint(auth_bp)
    app.register_blueprint(shop_bp)

    # Створення таблиць при першому запуску
    with app.app_context():
        db.create_all()
        print("[OK] База даних ініціалізована.")

    return app


if __name__ == "__main__":
    app = create_app()
    print("\nVeloShop запущено на http://127.0.0.1:5000\n")
    app.run(debug=True, port=5000)
