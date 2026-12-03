import sqlite3

from menu import FOOD

# Файл базы создаётся сам рядом с ботом.
# ponytail: обычный sqlite3 на время запроса останавливает бота. Для маленького бота это
# доли миллисекунды, при большой нагрузке нужно переходить на aiosqlite.
connection = sqlite3.connect("food.db")


def create_tables():
    connection.execute("""
        CREATE TABLE IF NOT EXISTS cart (
            user_id INTEGER,
            food_id TEXT,
            size TEXT,
            count INTEGER
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT,
            phone TEXT,
            address TEXT,
            items TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Оформление заказа, которое человек ещё не закончил.
    # step: "phone" — ждём телефон, "address" — ждём адрес, "confirm" — ждём кнопку «Подтвердить»
    connection.execute("""
        CREATE TABLE IF NOT EXISTS checkout (
            user_id INTEGER PRIMARY KEY,
            step TEXT,
            phone TEXT,
            address TEXT
        )
    """)
    connection.commit()


# ===================== Корзина =====================

def get_cart(user_id):
    """Возвращает корзину в виде словаря: {("pepperoni", "30 см"): 2, ("cola", "1 л"): 1}"""
    rows = connection.execute(
        "SELECT food_id, size, count FROM cart WHERE user_id = ? ORDER BY rowid",
        (user_id,),
    ).fetchall()

    cart = {}
    for food_id, size, count in rows:
        # Блюдо могли убрать из меню, пока оно лежало в корзине — такое пропускаем
        if food_id in FOOD and size in FOOD[food_id]["sizes"]:
            cart[(food_id, size)] = count
    return cart


def add_one(user_id, food_id, size):
    row = connection.execute(
        "SELECT count FROM cart WHERE user_id = ? AND food_id = ? AND size = ?",
        (user_id, food_id, size),
    ).fetchone()

    if row is None:
        connection.execute(
            "INSERT INTO cart (user_id, food_id, size, count) VALUES (?, ?, ?, 1)",
            (user_id, food_id, size),
        )
    else:
        connection.execute(
            "UPDATE cart SET count = count + 1 WHERE user_id = ? AND food_id = ? AND size = ?",
            (user_id, food_id, size),
        )
    connection.commit()


def remove_one(user_id, food_id, size):
    connection.execute(
        "UPDATE cart SET count = count - 1 WHERE user_id = ? AND food_id = ? AND size = ?",
        (user_id, food_id, size),
    )
    # Если стало 0 — убираем строчку совсем
    connection.execute("DELETE FROM cart WHERE count <= 0")
    connection.commit()


def clear_cart(user_id):
    connection.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
    connection.commit()


# ===================== Оформление заказа =====================

def start_checkout(user_id):
    # REPLACE: если человек уже начинал оформление — начинаем заново
    connection.execute(
        "INSERT OR REPLACE INTO checkout (user_id, step) VALUES (?, 'phone')",
        (user_id,),
    )
    connection.commit()


def get_checkout(user_id):
    """Возвращает {"step": ..., "phone": ..., "address": ...} или None, если оформления нет."""
    row = connection.execute(
        "SELECT step, phone, address FROM checkout WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    if row is None:
        return None
    return {"step": row[0], "phone": row[1], "address": row[2]}


def save_phone(user_id, phone):
    connection.execute(
        "UPDATE checkout SET phone = ?, step = 'address' WHERE user_id = ?",
        (phone, user_id),
    )
    connection.commit()


def save_address(user_id, address):
    connection.execute(
        "UPDATE checkout SET address = ?, step = 'confirm' WHERE user_id = ?",
        (address, user_id),
    )
    connection.commit()


def delete_checkout(user_id):
    connection.execute("DELETE FROM checkout WHERE user_id = ?", (user_id,))
    connection.commit()


# ===================== Заказы =====================

def save_order(user_id, name, phone, address, items):
    """Сохраняет заказ и возвращает его номер."""
    cursor = connection.execute(
        "INSERT INTO orders (user_id, name, phone, address, items) VALUES (?, ?, ?, ?, ?)",
        (user_id, name, phone, address, items),
    )
    connection.commit()
    return cursor.lastrowid
