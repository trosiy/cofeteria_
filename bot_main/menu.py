CATEGORIES = {
    "pizza": "🍕 Пицца",
    "burger": "🍔 Бургеры",
    "drink": "🥤 Напитки",
    "dessert": "🍰 Десерты",
}

FOOD = {
    "margherita": {"name": "Маргарита", "category": "pizza", "sizes": {"25 см": 45000, "30 см": 59000, "35 см": 75000}},
    "pepperoni": {"name": "Пепперони", "category": "pizza", "sizes": {"25 см": 52000, "30 см": 68000, "35 см": 85000}},
    "cheese": {"name": "Четыре сыра", "category": "pizza", "sizes": {"25 см": 58000, "30 см": 74000, "35 см": 92000}},
    "bbq": {"name": "Барбекю", "category": "pizza", "sizes": {"25 см": 55000, "30 см": 71000, "35 см": 89000}},
    "classic": {"name": "Классический бургер", "category": "burger", "sizes": {"Одинарный": 35000, "Двойной": 49000}},
    "cheeseburger": {"name": "Чизбургер", "category": "burger", "sizes": {"Одинарный": 38000, "Двойной": 53000}},
    "cola": {"name": "Кола", "category": "drink", "sizes": {"0.5 л": 9000, "1 л": 14000}},
    "juice": {"name": "Апельсиновый сок", "category": "drink", "sizes": {"0.3 л": 15000, "0.5 л": 22000}},
    "cheesecake": {"name": "Чизкейк", "category": "dessert", "sizes": {"Порция": 25000}},
    "brownie": {"name": "Брауни", "category": "dessert", "sizes": {"Порция": 18000}},
}


def price_text(price):
    # 150000 -> "150 000 сум"
    return f"{price:,}".replace(",", " ") + " сум"


def cart_text(cart):
    # cart = {("pepperoni", "30 см"): 2, ("cola", "1 л"): 1}
    text = ""
    total = 0
    for (food_id, size), count in cart.items():
        food = FOOD[food_id]
        price = food["sizes"][size] * count
        total = total + price
        text = text + f"{food['name']} ({size}) × {count} = {price_text(price)}\n"
    text = text + f"\nИтого: {price_text(total)}"
    return text
