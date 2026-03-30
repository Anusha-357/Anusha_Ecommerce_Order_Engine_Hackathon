import django.dispatch

ORDER_CREATED = django.dispatch.Signal()
PAYMENT_SUCCESS = django.dispatch.Signal()
PAYMENT_FAILED = django.dispatch.Signal()
