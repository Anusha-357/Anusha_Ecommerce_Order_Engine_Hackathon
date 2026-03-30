from django.utils import timezone
from datetime import timedelta
from sim.models import Order

class FraudDetectedException(Exception):
    pass

def check_fraud(user):
    """
    Block if more than 3 orders per minute.
    """
    one_minute_ago = timezone.now() - timedelta(minutes=1)
    recent_orders_count = Order.objects.filter(
        user=user, 
        created_at__gte=one_minute_ago,
        status__in=['PAID', 'PENDING']
    ).count()

    if recent_orders_count >= 3:
        raise FraudDetectedException(f"Fraud detected! User {user.username} tried making {recent_orders_count + 1} orders in less than a minute.")
