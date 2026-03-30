from django.db import transaction

def run_in_transaction(func):
    """
    Decorator to wrap a function execution block in `transaction.atomic()`.
    Any unhandled exception will automatically rollback the transaction.
    """
    def wrapper(*args, **kwargs):
        with transaction.atomic():
            return func(*args, **kwargs)
    return wrapper
