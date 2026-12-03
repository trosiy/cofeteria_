# Бот доставки еды

Telegram-бот на aiogram 3 (Python 3.14) + SQLite. Код в пяти файлах:

- `bot.py` — обработчики кнопок и запуск
- `menu.py` — блюда, цены, текст корзины
- `keyboards.py` — все клавиатуры
- `config.py` — токен и админы из `.env`
- `database.py` — корзины, оформление и заказы в `food.db`

Меню → категория → блюдо → размер → корзина → телефон → адрес → подтверждение.
Заказ приходит всем админам из `ADMIN_IDS`.

## Запуск

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
```

Создай файл `.env`:

```
BOT_TOKEN=токен_от_BotFather
ADMIN_IDS=111111111,222222222
```

```bash
python bot.py
```

Проверка без Telegram: `python test_bot.py`

## Как устроено

- Меню — словари `CATEGORIES` и `FOOD` в `menu.py`.
- Корзины, начатое оформление и заказы хранятся в `food.db` (создаётся сам) и переживают перезапуск.
- Кнопки передают обычные строки, например `"add:pepperoni:30 см"`, а обработчик
  разбирает их через `split(":")`. Поэтому в названиях размеров не должно быть двоеточия.
