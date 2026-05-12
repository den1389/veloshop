"""
MVC — Controller шар.
Обробляє HTTP-запити, викликає Model, передає дані у View.
"""
from flask import (Blueprint, render_template, request,
                   redirect, url_for, session, flash)

from models.facade import RegistrationFacade, UserRepository, EmailService
from models.builder import (BicycleDirector,
                             RegularBicycleBuilder,
                             ElectricBicycleBuilder)
from models.models import Order, User
from database.db import db

auth_bp = Blueprint("auth", __name__)
shop_bp = Blueprint("shop", __name__)

_registration_facade = RegistrationFacade()
_email_service = EmailService()


# ─────────────────────────────────────────────
# Auth controller
# ─────────────────────────────────────────────

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "")
        phone = request.form.get("phone", "")
        password = request.form.get("password", "")

        success, errors, user = _registration_facade.register(
            name, email, phone, password
        )
        if success:
            session["user_id"] = user.id
            session["user_name"] = user.name
            flash("Реєстрація успішна! Перевірте вашу пошту.", "success")
            return redirect(url_for("shop.catalog"))
        else:
            return render_template("register.html", errors=errors,
                                   form_data=request.form)

    return render_template("register.html", errors=[], form_data={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        user = UserRepository.get_by_email(email)
        import hashlib
        pw_hash = hashlib.sha256(password.encode()).hexdigest()

        if user and user.password_hash == pw_hash:
            session["user_id"] = user.id
            session["user_name"] = user.name
            flash(f"Ласкаво просимо, {user.name}!", "success")
            return redirect(url_for("shop.catalog"))
        else:
            return render_template("login.html",
                                   error="Невірна пошта або пароль.",
                                   form_data=request.form)

    return render_template("login.html", error=None, form_data={})


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Ви вийшли з системи.", "info")
    return redirect(url_for("auth.login"))


# ─────────────────────────────────────────────
# Shop controller
# ─────────────────────────────────────────────

@shop_bp.route("/")
def index():
    return redirect(url_for("shop.catalog"))


@shop_bp.route("/catalog")
def catalog():
    return render_template("catalog.html",
                           user_name=session.get("user_name"))


@shop_bp.route("/order/<bike_type>", methods=["GET", "POST"])
def order(bike_type: str):
    if "user_id" not in session:
        flash("Для оформлення замовлення потрібно увійти в систему.", "warning")
        return redirect(url_for("auth.login"))

    if bike_type not in ("regular", "electric"):
        return redirect(url_for("shop.catalog"))

    if request.method == "POST":
        color = request.form.get("color", "Чорний")
        frame = request.form.get("frame", "Алюміній")
        wheel_size = request.form.get("wheel_size", "26")
        brakes = request.form.get("brakes", "Дискові гідравлічні")
        gears = int(request.form.get("gears", 21))
        motor_power = request.form.get("motor_power", "250 Вт")
        battery = request.form.get("battery", "36V 10Ah")
        max_speed = request.form.get("max_speed", "25 км/год")

        # ─── Builder + Director ───────────────────────────────────────
        # Один і той самий метод build_order() для обох типів велосипедів
        if bike_type == "electric":
            builder = ElectricBicycleBuilder()
        else:
            builder = RegularBicycleBuilder()

        director = BicycleDirector(builder)
        bicycle = director.build_order(
            color=color, frame=frame, wheel_size=wheel_size,
            brakes=brakes, gears=gears,
            motor_power=motor_power if bike_type == "electric" else None,
            battery_capacity=battery if bike_type == "electric" else None,
            max_speed=max_speed if bike_type == "electric" else None,
        )
        # ─────────────────────────────────────────────────────────────

        # Зберегти замовлення у БД
        bike_dict = bicycle.to_dict()
        order_record = Order(
            user_id=session["user_id"],
            bike_type=bike_dict["bike_type"],
            frame=bike_dict["frame"],
            wheel_size=bike_dict["wheel_size"],
            brakes=bike_dict["brakes"],
            gears=bike_dict["gears"],
            color=bike_dict["color"],
            motor_power=bike_dict.get("motor_power"),
            battery_capacity=bike_dict.get("battery_capacity"),
            max_speed=bike_dict.get("max_speed"),
        )
        db.session.add(order_record)
        db.session.commit()

        # Надіслати email з підтвердженням замовлення
        user = User.query.get(session["user_id"])
        _email_service.send_order_confirmation(
            user, f"Замовлення #{order_record.id}: {bicycle}"
        )

        flash("Замовлення успішно оформлено!", "success")
        return redirect(url_for("shop.my_orders"))

    return render_template("order.html",
                           bike_type=bike_type,
                           user_name=session.get("user_name"))


@shop_bp.route("/my-orders")
def my_orders():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    orders = (Order.query
              .filter_by(user_id=session["user_id"])
              .order_by(Order.created_at.desc())
              .all())
    return render_template("my_orders.html",
                           orders=orders,
                           user_name=session.get("user_name"))
