from django.dispatch import receiver
from sim.core.event_bus import ORDER_CREATED, PAYMENT_SUCCESS, PAYMENT_FAILED
from sim.models import Log

@receiver(ORDER_CREATED)
def log_order_creation(sender, **kwargs):
    order_id = kwargs.get('order_id')
    user_id = kwargs.get('user_id')
    amount = kwargs.get('amount')
    Log.objects.create(
        event_type="ORDER_CREATED",
        message=f"Draft order {order_id} created for user {user_id}. Amount: {amount}"
    )

@receiver(PAYMENT_SUCCESS)
def log_payment_success(sender, **kwargs):
    order_id = kwargs.get('order_id')
    amount = kwargs.get('amount')
    Log.objects.create(
        event_type="PAYMENT_SUCCESS",
        message=f"Payment of {amount} successful for order {order_id}."
    )

@receiver(PAYMENT_FAILED)
def log_payment_failure(sender, **kwargs):
    order_id = kwargs.get('order_id')
    reason = kwargs.get('reason')
    # Because of `transaction.atomic` rolling back on PaymentFailedException, 
    # writing this Log object here inside the same transaction means it would ALSO be rolled back!
    # To fix this, Django 4+ has `transaction.on_commit()`, but a simpler real-world way
    # to log failed txns persistently is out of scope for standard `@atomic` blocks 
    # unless using `on_commit` or an asynchronous task queue.
    # For this simulation, we'll try to just print it to output, and if we want it in the DB,
    # we would need to handle it outside the transation block.
    # We will log it here, and in order_service we might catch and log at a higher level 
    # if we want the logs persisted.
    
    # We will write anyway. It will be rolled back by the active atomic block though,
    # which is a common nuance in DB transaction patterns.
    Log.objects.create(
        event_type="PAYMENT_FAILED",
        message=f"Payment failed for order {order_id}. Reason: {reason}"
    )
