"""
Патерн Facade
Приховує складність процесу реєстрації (валідація → збереження → email).
"""
import re
import hashlib
import logging
from typing import Tuple

from database.db import db
from models.models import User

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# Підсистема 1: Валідатор
# ─────────────────────────────────────────────
class UserValidator:
    """Перевірка даних користувача на наявність помилок."""

    EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    PHONE_RE = re.compile(r"^\+?[\d\s\-()]{7,20}$")

    def validate(self, name: str, email: str,
                 phone: str, password: str) -> list[str]:
        errors = []
        if len(name.strip()) < 2:
            errors.append("Ім'я повинне містити щонайменше 2 символи.")
        if not self.EMAIL_RE.match(email):
            errors.append("Невірний формат електронної пошти.")
        if not self.PHONE_RE.match(phone):
            errors.append("Невірний формат номера телефону.")
        if len(password) < 6:
            errors.append("Пароль повинен містити щонайменше 6 символів.")
        return errors


# ─────────────────────────────────────────────
# Підсистема 2: Репозиторій користувачів
# ─────────────────────────────────────────────
class UserRepository:
    """Збереження та отримання даних користувачів із бази даних."""

    @staticmethod
    def email_exists(email: str) -> bool:
        return User.query.filter_by(email=email).first() is not None

    @staticmethod
    def save(name: str, email: str, phone: str, password: str) -> User:
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        user = User(
            name=name.strip(),
            email=email.strip().lower(),
            phone=phone.strip(),
            password_hash=password_hash,
        )
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def get_by_email(email: str) -> User | None:
        return User.query.filter_by(email=email.strip().lower()).first()


# ─────────────────────────────────────────────
# Підсистема 3: Email-сервіс
# ─────────────────────────────────────────────
class EmailService:
    """Імітація надсилання електронних листів (mock, без SMTP)."""

    @staticmethod
    def send_confirmation(user: User):
        # У реальному проекті тут був би smtplib або SendGrid/Mailgun
        logger.info(
            "[EMAIL] Лист з підтвердженням реєстрації надіслано на %s",
            user.email,
        )
        print(
            f"\n[EMAIL MOCK] Лист надіслано на {user.email}\n"
            f"   Привіт, {user.name}! Ваш акаунт успішно зареєстровано.\n"
        )

    @staticmethod
    def send_order_confirmation(user: User, order_info: str):
        logger.info(
            "[EMAIL] Підтвердження замовлення надіслано на %s",
            user.email,
        )
        print(
            f"\n[EMAIL MOCK] Підтвердження замовлення на {user.email}\n"
            f"   {order_info}\n"
        )


# ─────────────────────────────────────────────
# FACADE
# ─────────────────────────────────────────────
class RegistrationFacade:
    """
    Facade — єдина точка входу для всього процесу реєстрації:
    валідація → перевірка унікальності → збереження → email.
    """

    def __init__(self):
        self._validator = UserValidator()
        self._repo = UserRepository()
        self._email_service = EmailService()

    def register(self, name: str, email: str,
                 phone: str, password: str) -> Tuple[bool, list[str], User | None]:
        """
        Повертає (success, errors, user).
        Крок 1 — перевірка на помилки
        Крок 2 — збереження у БД
        Крок 3 — надсилання email
        """
        # Крок 1: валідація
        errors = self._validator.validate(name, email, phone, password)
        if errors:
            return False, errors, None

        # Перевірка унікальності email
        if self._repo.email_exists(email):
            return False, ["Користувач з такою поштою вже зареєстрований."], None

        # Крок 2: збереження у БД
        user = self._repo.save(name, email, phone, password)

        # Крок 3: надсилання листа
        self._email_service.send_confirmation(user)

        return True, [], user
