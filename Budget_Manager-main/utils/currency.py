CURRENCIES = {
    "INR": {"symbol": "₹", "name": "Indian Rupee"},
    "USD": {"symbol": "$", "name": "US Dollar"},
    "EUR": {"symbol": "€", "name": "Euro"},
    "GBP": {"symbol": "£", "name": "British Pound"},
    "JPY": {"symbol": "¥", "name": "Japanese Yen"},
    "AUD": {"symbol": "A$", "name": "Australian Dollar"},
}


def get_currency_symbol(code: str) -> str:
    return CURRENCIES.get(code, CURRENCIES["INR"])["symbol"]


def fmt(amount, currency_code="INR") -> str:
    sym = get_currency_symbol(currency_code)
    return f"{sym}{float(amount):,.2f}"
