# 🚴 VeloShop — Лабораторна робота №2

Веб-застосунок для продажу велосипедів.  
**Архітектура:** MVC | **Патерни:** Builder, Facade

---

## Встановлення та запуск

```bash
pip install flask flask-sqlalchemy
cd bike_shop
python app.py
```

Відкрийте http://127.0.0.1:5000

---

## Структура проекту

```
bike_shop/
├── app.py                        # Точка входу Flask
├── database/
│   └── db.py                     # SQLAlchemy init
├── models/
│   ├── builder.py                # Патерн Builder (Product, Builders, Director)
│   ├── facade.py                 # Патерн Facade (Registration)
│   └── models.py                 # MVC Model (User, Order)
├── controllers/
│   └── controllers.py            # MVC Controller (Blueprint routes)
└── templates/                    # MVC View (Jinja2 шаблони)
    ├── base.html
    ├── register.html
    ├── login.html
    ├── catalog.html
    ├── order.html
    └── my_orders.html
```

---

## Реалізовані вимоги

### Патерн Builder
- `Bicycle` — базовий клас **Product** для обох типів велосипедів
- `BicycleBuilder` — абстрактний Builder
- `RegularBicycleBuilder` — конкретний Builder для звичайного велосипеда
- `ElectricBicycleBuilder` — конкретний Builder для електровелосипеда
- `BicycleDirector.build_order()` — **один і той самий метод** для обох типів

### Патерн Facade
`RegistrationFacade.register()` приховує три кроки:
1. `UserValidator` — перевірка даних на помилки
2. `UserRepository` — збереження у базу даних (SQLite)
3. `EmailService` — надсилання email з підтвердженням

### Архітектура MVC
- **Model** — `models.py` (User, Order), `builder.py`, `facade.py`
- **View** — `templates/*.html` (Jinja2)
- **Controller** — `controllers.py` (Flask Blueprints)

### Функціональність
- ✅ Реєстрація з валідацією (ім'я, email, телефон, пароль)
- ✅ Збереження у SQLite
- ✅ Email-підтвердження після реєстрації (mock-лог)
- ✅ Авторизація / вихід
- ✅ Замовлення звичайного велосипеда
- ✅ Замовлення електровелосипеда (з параметрами двигуна та акумулятора)
- ✅ Перегляд власних замовлень
