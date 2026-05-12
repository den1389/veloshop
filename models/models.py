"""
MVC — Model шар: SQLAlchemy-моделі для User та Order.
"""
from datetime import datetime
from database.db import db


class User(db.Model):
    """Модель користувача."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_confirmed = db.Column(db.Boolean, default=False)

    orders = db.relationship("Order", backref="user", lazy=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "registered_at": self.registered_at.strftime("%Y-%m-%d %H:%M"),
        }


class Order(db.Model):
    """Модель замовлення велосипеда."""
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    bike_type = db.Column(db.String(50), nullable=False)
    frame = db.Column(db.String(100), nullable=False)
    wheel_size = db.Column(db.String(10), nullable=False)
    brakes = db.Column(db.String(100), nullable=False)
    gears = db.Column(db.Integer, nullable=False)
    color = db.Column(db.String(50), nullable=False)
    # Поля лише для електровелосипедів
    motor_power = db.Column(db.String(50), nullable=True)
    battery_capacity = db.Column(db.String(50), nullable=True)
    max_speed = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        d = {
            "id": self.id,
            "bike_type": self.bike_type,
            "frame": self.frame,
            "wheel_size": self.wheel_size,
            "brakes": self.brakes,
            "gears": self.gears,
            "color": self.color,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
        }
        if self.motor_power:
            d["motor_power"] = self.motor_power
            d["battery_capacity"] = self.battery_capacity
            d["max_speed"] = self.max_speed
        return d
