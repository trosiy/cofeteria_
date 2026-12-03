# Проверка без Telegram: python test_bot.py
from keyboards import cart_keyboard
from menu import FOOD, cart_text, price_text

assert price_text(150000) == "150 000 сум"

cart = {("pepperoni", "30 см"): 2, ("cola", "1 л"): 1}
assert "Итого: 150 000 сум" in cart_text(cart)  # 68000 * 2 + 14000

# В Telegram callback_data может быть максимум 64 байта
for food_id, food in FOOD.items():
    for size in food["sizes"]:
        # ":" внутри названия размера сломал бы split(":")
        assert ":" not in size
        keyboard = cart_keyboard({(food_id, size): 1})
        for row in keyboard.inline_keyboard:
            for button in row:
                assert len(button.callback_data.encode()) <= 64, button.callback_data

print("OK")

# ===================== База данных (во временной базе в памяти) =====================
import sqlite3

import database

database.connection = sqlite3.connect(":memory:")
database.create_tables()

database.add_one(1, "pepperoni", "30 см")
database.add_one(1, "pepperoni", "30 см")
database.add_one(1, "cola", "1 л")
database.add_one(2, "brownie", "Порция")  # чужая корзина
assert database.get_cart(1) == {("pepperoni", "30 см"): 2, ("cola", "1 л"): 1}

database.remove_one(1, "cola", "1 л")  # было 1 — строчка удаляется
assert database.get_cart(1) == {("pepperoni", "30 см"): 2}
assert database.get_cart(2) == {("brownie", "Порция"): 1}

database.start_checkout(1)
database.save_phone(1, "+998901234567")
database.save_address(1, "ул. Навои, 1")
assert database.get_checkout(1) == {"step": "confirm", "phone": "+998901234567", "address": "ул. Навои, 1"}
assert database.save_order(1, "Тест", "+998901234567", "ул. Навои, 1", "текст") == 1
database.delete_checkout(1)
assert database.get_checkout(1) is None

print("OK база")
