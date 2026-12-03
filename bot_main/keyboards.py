from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from menu import CATEGORIES, FOOD, price_text


# ===================== Кнопки внизу экрана =====================

def main_keyboard():
    buttons = [[KeyboardButton(text="🍕 Меню"), KeyboardButton(text="🛒 Корзина")]]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


def phone_keyboard():
    buttons = [[KeyboardButton(text="📱 Отправить номер", request_contact=True)]]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


# ===================== Кнопки под сообщением =====================

def categories_keyboard():
    buttons = []
    for category_id, category_name in CATEGORIES.items():
        buttons.append([InlineKeyboardButton(text=category_name, callback_data="category:" + category_id)])
    buttons.append([InlineKeyboardButton(text="🛒 Корзина", callback_data="cart")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def food_keyboard(category_id):
    buttons = []
    for food_id, food in FOOD.items():
        if food["category"] == category_id:
            buttons.append([InlineKeyboardButton(text=food["name"], callback_data="food:" + food_id)])
    buttons.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def sizes_keyboard(food_id):
    food = FOOD[food_id]
    buttons = []
    for size, price in food["sizes"].items():
        text = f"➕ {size} — {price_text(price)}"
        buttons.append([InlineKeyboardButton(text=text, callback_data=f"add:{food_id}:{size}")])
    buttons.append([
        InlineKeyboardButton(text="⬅️ Назад", callback_data="category:" + food["category"]),
        InlineKeyboardButton(text="🛒 Корзина", callback_data="cart"),
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def cart_keyboard(cart):
    buttons = []
    for food_id, size in cart:
        name = FOOD[food_id]["name"]
        buttons.append([
            InlineKeyboardButton(text="➖", callback_data=f"minus:{food_id}:{size}"),
            InlineKeyboardButton(text=f"{name} ({size})", callback_data="nothing"),
            InlineKeyboardButton(text="➕", callback_data=f"plus:{food_id}:{size}"),
        ])
    if cart:
        buttons.append([
            InlineKeyboardButton(text="🗑 Очистить", callback_data="clear"),
            InlineKeyboardButton(text="✅ Оформить", callback_data="checkout"),
        ])
    buttons.append([InlineKeyboardButton(text="⬅️ В меню", callback_data="menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def confirm_keyboard():
    buttons = [[
        InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="cancel"),
    ]]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
