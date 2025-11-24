def extract_product_from_message(user_message):
    """Simple product extractor (case-insensitive)."""
    message_lower = user_message.lower()

    products = [
        'pepsi', 'mountain dew', '7up', 'mirinda',
        'tropicana', 'slice', 'appy fizz', 'evervess',
        "lay's", 'cheetos', 'doritos', 'baked lay'
    ]

    for product in products:
        if product in message_lower:
            return {
                'found': True,
                'product': product,
                'type': 'beverage' if product in ['pepsi', 'mountain dew', '7up', 'mirinda', 'tropicana', 'slice', 'appy fizz', 'evervess'] else 'food'
            }

    return {'found': False, 'type': 'unknown'}


def get_products_by_category(category=None):
    products = {
        'beverages': ['Pepsi', 'Mountain Dew', '7UP', 'Mirinda', 'Tropicana', 'Slice', 'Appy Fizz', 'Evervess'],
        'food': ["Lay's Chips", 'Cheetos', 'Doritos', "Baked Lay's"]
    }

    if category:
        return products.get(category.lower(), [])

    return products


def is_asking_for_products(user_message: str) -> bool:
    """Return True if the user's message appears to be asking about products or categories."""
    if not user_message:
        return False
    msg = user_message.lower()
    keywords = ['show products', 'what products', 'available', 'beverages', 'food', 'catalog', 'menu', 'list', 'price', 'snacks', 'drinks']
    return any(kw in msg for kw in keywords)


def extract_quantity_from_message(user_message):
    """Extract numeric quantity from a message."""
    import re
    match = re.search(r'(\d+)\s*(units?|bottles?|packs?|cans?|boxes?|qty)?', user_message.lower())
    if match:
        return {'found': True, 'quantity': int(match.group(1))}
    return {'found': False, 'quantity': None}
