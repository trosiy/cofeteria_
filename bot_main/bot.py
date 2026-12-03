import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message

import database
from config import ADMIN_IDS, BOT_TOKEN
from keyboards import (
    cart_keyboard,
    categories_keyboard,
    confirm_keyboard,
    food_keyboard,
    main_keyboard,
    phone_keyboard,
    sizes_keyboard,
)
from menu import CATEGORIES, FOOD, cart_text

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def show_cart(user_id):
    cart = database.get_cart(user_id)
    if not cart:
        return "🛒 Корзина пуста", cart_keyboard(cart)
    return "🛒 Корзина\n\n" + cart_text(cart), cart_keyboard(cart)


# ===================== Команды и кнопки внизу экрана =====================
# Любая из них прерывает начатое оформление заказа

@dp.message(CommandStart())
async def start(message: Message):
    database.delete_checkout(message.from_user.id)
    await message.answer("Привет! Выбери еду в меню 👇", reply_markup=main_keyboard())


@dp.message(F.text == "🍕 Меню")
async def menu_button(message: Message):
    database.delete_checkout(message.from_user.id)
    await message.answer("Выбери категорию:", reply_markup=categories_keyboard())


@dp.message(F.text == "🛒 Корзина")
async def cart_button(message: Message):
    database.delete_checkout(message.from_user.id)
    text, keyboard = show_cart(message.from_user.id)
    await message.answer(text, reply_markup=keyboard)


# ===================== Кнопки под сообщением =====================

@dp.callback_query(F.data == "menu")
async def open_menu(callback: CallbackQuery):
    await callback.message.edit_text("Выбери категорию:", reply_markup=categories_keyboard())
    await callback.answer()


@dp.callback_query(F.data.startswith("category:"))
async def open_category(callback: CallbackQuery):
    category_id = callback.data.split(":")[1]
    await callback.message.edit_text(CATEGORIES[category_id], reply_markup=food_keyboard(category_id))
    await callback.answer()


@dp.callback_query(F.data.startswith("food:"))
async def open_food(callback: CallbackQuery):
    food_id = callback.data.split(":")[1]
    name = FOOD[food_id]["name"]
    await callback.message.edit_text(f"{name}\n\nВыбери размер:", reply_markup=sizes_keyboard(food_id))
    await callback.answer()


@dp.callback_query(F.data.startswith("add:"))
async def add_to_cart(callback: CallbackQuery):
    # callback.data выглядит так: "add:pepperoni:30 см"
    parts = callback.data.split(":")
    food_id = parts[1]
    size = parts[2]

    database.add_one(callback.from_user.id, food_id, size)
    await callback.answer(f"Добавлено: {FOOD[food_id]['name']} ({size})")


@dp.callback_query(F.data == "cart")
async def open_cart(callback: CallbackQuery):
    text, keyboard = show_cart(callback.from_user.id)
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@dp.callback_query(F.data.startswith("plus:") | F.data.startswith("minus:"))
async def change_count(callback: CallbackQuery):
    # callback.data выглядит так: "plus:pepperoni:30 см" или "minus:pepperoni:30 см"
    parts = callback.data.split(":")
    action = parts[0]
    food_id = parts[1]
    size = parts[2]

    if action == "plus":
        database.add_one(callback.from_user.id, food_id, size)
    else:
        database.remove_one(callback.from_user.id, food_id, size)

    text, keyboard = show_cart(callback.from_user.id)
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer()


@dp.callback_query(F.data == "clear")
async def clear_cart(callback: CallbackQuery):
    database.clear_cart(callback.from_user.id)
    text, keyboard = show_cart(callback.from_user.id)
    await callback.message.edit_text(text, reply_markup=keyboard)
    await callback.answer("Корзина очищена")


@dp.callback_query(F.data == "nothing")
async def nothing(callback: CallbackQuery):
    # Кнопка с названием в корзине ничего не делает
    await callback.answer()


# ===================== Оформление заказа =====================

@dp.callback_query(F.data == "checkout")
async def checkout(callback: CallbackQuery):
    if not database.get_cart(callback.from_user.id):
        await callback.answer("Корзина пуста", show_alert=True)
        return
    database.start_checkout(callback.from_user.id)
    await callback.message.answer("Отправь номер телефона кнопкой ниже или напиши его:", reply_markup=phone_keyboard())
    await callback.answer()


@dp.callback_query(F.data == "confirm")
async def confirm(callback: CallbackQuery):
    user = callback.from_user
    cart = database.get_cart(user.id)
    order = database.get_checkout(user.id)
    if not cart or order is None or order["step"] != "confirm":
        await callback.answer("Заказ устарел, оформи заново", show_alert=True)
        return

    items = cart_text(cart)
    order_id = database.save_order(user.id, user.full_name, order["phone"], order["address"], items)
    database.clear_cart(user.id)
    database.delete_checkout(user.id)

    await callback.message.edit_text(f"✅ Заказ №{order_id} принят! Скоро с тобой свяжемся.\n\n{items}")
    await callback.answer()

    # Отправляем заказ всем админам
    admin_text = f"🆕 Заказ №{order_id} от {user.full_name}\n📱 {order['phone']}\n📍 {order['address']}\n\n{items}"
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, admin_text)
        except Exception as error:
            # Например, админ ни разу не нажал /start у бота
            print("Не получилось отправить заказ админу", admin_id, error)


@dp.callback_query(F.data == "cancel")
async def cancel(callback: CallbackQuery):
    database.delete_checkout(callback.from_user.id)
    await callback.message.edit_text("Заказ отменён. Корзина сохранилась.")
    await callback.answer()


# Этот обработчик стоит последним: сюда попадают все остальные сообщения
@dp.message()
async def any_message(message: Message):
    user_id = message.from_user.id
    order = database.get_checkout(user_id)
    step = None
    if order is not None:
        step = order["step"]

    if step == "phone":
        if message.contact:
            phone = message.contact.phone_number
        elif message.text:
            phone = message.text
        else:
            await message.answer("Отправь номер телефона")
            return
        database.save_phone(user_id, phone)

        await message.answer("Теперь напиши адрес доставки:", reply_markup=main_keyboard())

    elif step == "address":
        if not message.text:
            await message.answer("Напиши адрес текстом")
            return
        database.save_address(user_id, message.text)
        text = f"Проверь заказ:\n\n{cart_text(database.get_cart(user_id))}\n\n📱 {order['phone']}\n📍 {message.text}"
        await message.answer(text, reply_markup=confirm_keyboard())

    else:
        await message.answer("Нажми «🍕 Меню», чтобы выбрать еду", reply_markup=main_keyboard())


# ===================== Запуск =====================

async def main():
    logging.basicConfig(level=logging.INFO)
    database.create_tables()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
