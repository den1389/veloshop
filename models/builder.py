"""
Патерн Builder
Product – базовий клас для електровелосипедів та звичайних велосипедів.
"""
from abc import ABC, abstractmethod


# ─────────────────────────────────────────────
# PRODUCT (базовий клас)
# ─────────────────────────────────────────────
class Bicycle:
    """Базовий клас Product для обох типів велосипедів."""

    def __init__(self):
        self.bike_type: str = ""
        self.frame: str = ""
        self.wheel_size: str = ""
        self.brakes: str = ""
        self.gears: int = 0
        self.color: str = ""
        # Специфічні поля для електровелосипеда
        self.motor_power: str | None = None
        self.battery_capacity: str | None = None
        self.max_speed: str | None = None

    def __repr__(self) -> str:
        parts = [
            f"Тип: {self.bike_type}",
            f"Рама: {self.frame}",
            f"Колеса: {self.wheel_size}\"",
            f"Гальма: {self.brakes}",
            f"Передачі: {self.gears}",
            f"Колір: {self.color}",
        ]
        if self.motor_power:
            parts += [
                f"Двигун: {self.motor_power}",
                f"Акумулятор: {self.battery_capacity}",
                f"Макс. швидкість: {self.max_speed}",
            ]
        return " | ".join(parts)

    def to_dict(self) -> dict:
        d = {
            "bike_type": self.bike_type,
            "frame": self.frame,
            "wheel_size": self.wheel_size,
            "brakes": self.brakes,
            "gears": self.gears,
            "color": self.color,
        }
        if self.motor_power:
            d.update({
                "motor_power": self.motor_power,
                "battery_capacity": self.battery_capacity,
                "max_speed": self.max_speed,
            })
        return d


# ─────────────────────────────────────────────
# ABSTRACT BUILDER
# ─────────────────────────────────────────────
class BicycleBuilder(ABC):
    """Абстрактний клас Builder."""

    def __init__(self):
        self._bicycle = Bicycle()

    def reset(self):
        self._bicycle = Bicycle()

    @abstractmethod
    def set_frame(self, frame: str): ...

    @abstractmethod
    def set_wheels(self, size: str): ...

    @abstractmethod
    def set_brakes(self, brakes: str): ...

    @abstractmethod
    def set_gears(self, gears: int): ...

    @abstractmethod
    def set_color(self, color: str): ...

    def get_result(self) -> Bicycle:
        result = self._bicycle
        self.reset()
        return result


# ─────────────────────────────────────────────
# CONCRETE BUILDER 1 — Звичайний велосипед
# ─────────────────────────────────────────────
class RegularBicycleBuilder(BicycleBuilder):
    """Конкретний Builder для звичайного велосипеда."""

    def __init__(self):
        super().__init__()
        self._bicycle.bike_type = "Звичайний велосипед"

    def set_frame(self, frame: str):
        self._bicycle.frame = frame
        return self

    def set_wheels(self, size: str):
        self._bicycle.wheel_size = size
        return self

    def set_brakes(self, brakes: str):
        self._bicycle.brakes = brakes
        return self

    def set_gears(self, gears: int):
        self._bicycle.gears = gears
        return self

    def set_color(self, color: str):
        self._bicycle.color = color
        return self


# ─────────────────────────────────────────────
# CONCRETE BUILDER 2 — Електровелосипед
# ─────────────────────────────────────────────
class ElectricBicycleBuilder(BicycleBuilder):
    """Конкретний Builder для електровелосипеда."""

    def __init__(self):
        super().__init__()
        self._bicycle.bike_type = "Електровелосипед"

    def set_frame(self, frame: str):
        self._bicycle.frame = frame
        return self

    def set_wheels(self, size: str):
        self._bicycle.wheel_size = size
        return self

    def set_brakes(self, brakes: str):
        self._bicycle.brakes = brakes
        return self

    def set_gears(self, gears: int):
        self._bicycle.gears = gears
        return self

    def set_color(self, color: str):
        self._bicycle.color = color
        return self

    def set_motor(self, power: str):
        self._bicycle.motor_power = power
        return self

    def set_battery(self, capacity: str):
        self._bicycle.battery_capacity = capacity
        return self

    def set_max_speed(self, speed: str):
        self._bicycle.max_speed = speed
        return self


# ─────────────────────────────────────────────
# DIRECTOR
# ─────────────────────────────────────────────
class BicycleDirector:
    """
    Director — будує велосипед за допомогою одного й того ж методу
    незалежно від типу (звичайний або електро).
    """

    def __init__(self, builder: BicycleBuilder):
        self._builder = builder

    def set_builder(self, builder: BicycleBuilder):
        self._builder = builder

    # ← Один і той самий метод для обох типів замовлення
    def build_order(self, color: str, frame: str,
                    wheel_size: str, brakes: str, gears: int,
                    motor_power: str | None = None,
                    battery_capacity: str | None = None,
                    max_speed: str | None = None) -> Bicycle:
        """
        Єдиний метод для створення замовлення будь-якого велосипеда.
        Патерн Builder дозволяє використовувати один і той самий виклик
        як для RegularBicycleBuilder, так і для ElectricBicycleBuilder.
        """
        self._builder.set_frame(frame)
        self._builder.set_wheels(wheel_size)
        self._builder.set_brakes(brakes)
        self._builder.set_gears(gears)
        self._builder.set_color(color)

        if isinstance(self._builder, ElectricBicycleBuilder):
            self._builder.set_motor(motor_power or "250 Вт")
            self._builder.set_battery(battery_capacity or "36V 10Ah")
            self._builder.set_max_speed(max_speed or "25 км/год")

        return self._builder.get_result()
