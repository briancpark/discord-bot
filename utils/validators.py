from typing import Tuple

def validate_price(price_str: str) -> Tuple[bool, float]:
    try:
        price = float(price_str)
        if price <= 0:
            return False, 0.0
        return True, price
    except (ValueError, TypeError):
        return False, 0.0

def validate_condition(condition: str) -> bool:
    return condition.lower() in ['above', 'below']

def validate_limit(limit: int, min_val: int = 1, max_val: int = 10) -> bool:
    return min_val <= limit <= max_val
