from decimal import Decimal

def apply_discount(total_amount, total_quantity):
    """
    Applies business rules for discounts:
    - Total > 1000 -> 10% discount
    - Quantity > 3 -> an extra 5% discount
    Returns the final discounted total.
    """
    discount_multiplier = Decimal('1.00')
    
    if total_amount > Decimal('1000.00'):
        discount_multiplier -= Decimal('0.10')
        
    if total_quantity > 3:
        discount_multiplier -= Decimal('0.05')
        
    return max(total_amount * discount_multiplier, Decimal('0.00'))
