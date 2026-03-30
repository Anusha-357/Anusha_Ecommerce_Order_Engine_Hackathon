import random
import time
from sim.engines.failure_engine import is_payment_failure_forced

class PaymentFailedException(Exception):
    pass

def process_payment(order, amount):
    """
    Simulates payment processing.
    Random success/failure unless forced failure is toggled on.
    """
    # Simulate processing time
    time.sleep(1)

    if is_payment_failure_forced():
        raise PaymentFailedException(f"Payment intentionally failed for Order ID: {order.id}")

    # Randomly fail 10% of the time to simulate real-world flakiness 
    if random.random() < 0.1:
        raise PaymentFailedException(f"Random network failure during payment for Order ID: {order.id}")
        
    return True
