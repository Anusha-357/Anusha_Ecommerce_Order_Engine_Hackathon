from django.db import transaction
from sim.models import Order, OrderItem
from sim.core.transaction_manager import run_in_transaction
from sim.core.event_bus import ORDER_CREATED, PAYMENT_SUCCESS, PAYMENT_FAILED
from sim.services.cart_service import get_or_create_cart, clear_cart
from sim.services.inventory_service import reserve_stock
from sim.services.payment_service import process_payment, PaymentFailedException
from sim.engines.discount_engine import apply_discount
from sim.engines.fraud_engine import check_fraud

@run_in_transaction
def create_order_from_cart(user_id):
    """
    Converts a cart to an order.
    1. Check for fraud.
    2. Sum cart totals.
    3. Apply discounts.
    4. Reserve inventory (row-level locking).
    5. Process payment.
    6. Broadcast events on success/failure.
    Transactions rollback everything upon any Exception.
    """
    cart = get_or_create_cart(user_id)
    cart_items = cart.items.select_related('product').all()
    
    if not cart_items.exists():
        raise Exception("Cart is empty.")
    
    # 1. Fraud Check
    check_fraud(cart.user)

    total_amount = sum(item.product.price * item.quantity for item in cart_items)
    total_quantity = sum(item.quantity for item in cart_items)

    # 2. Discount Engine
    final_amount = apply_discount(total_amount, total_quantity)

    # 3. Create Draft Order
    order = Order.objects.create(user=cart.user, total_amount=final_amount, status='PENDING')
    ORDER_CREATED.send(sender=Order, order_id=order.id, user_id=user_id, amount=final_amount)

    # 4. Reserve Inventory AND Create Order Items
    for item in cart_items:
        reserve_stock(item.product.id, item.quantity)
        OrderItem.objects.create(order=order, product=item.product, quantity=item.quantity)

    # 5. Process Payment
    try:
        process_payment(order, final_amount)
    except PaymentFailedException as e:
        order.status = 'FAILED'
        order.save()
        PAYMENT_FAILED.send(sender=Order, order_id=order.id, reason=str(e))
        # Wait, if we want this transaction to roll back inventory, we MUST re-raise 
        # the exception to trigger `@transaction.atomic` to abort everything.
        raise e 

    # 6. Finalize Success
    order.status = 'PAID'
    order.save()
    PAYMENT_SUCCESS.send(sender=Order, order_id=order.id, amount=final_amount)

    # 7. Clear Cart on Success
    clear_cart(user_id)

    return order
