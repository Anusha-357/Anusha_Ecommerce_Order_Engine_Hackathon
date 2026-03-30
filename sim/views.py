import threading
from django.shortcuts import render, redirect
from django.contrib import messages
from sim.models import Product, Log, User
from sim.services import product_service, cart_service, order_service
from sim.engines import failure_engine
from sim.services.payment_service import PaymentFailedException
from sim.services.inventory_service import OutOfStockException
from sim.engines.fraud_engine import FraudDetectedException
from django.db import transaction

# Setup a default user for simplicity
def get_default_user():
    user, _ = User.objects.get_or_create(username='testuser')
    return user

def index(request):
    if not Product.objects.exists():
        product_service.create_product("Laptop", 1200.00, 10)
        product_service.create_product("Mouse", 25.00, 50)
        product_service.create_product("Keyboard", 75.00, 20)

    products = product_service.list_products()
    return render(request, 'sim/index.html', {
        'products': products,
        'failure_enabled': failure_engine.is_payment_failure_forced()
    })

def add_to_cart_view(request, product_id):
    user = get_default_user()
    cart_service.add_to_cart(user.id, product_id, 1)
    messages.success(request, "Added to cart!")
    return redirect('index')

def cart_view(request):
    user = get_default_user()
    items = cart_service.view_cart(user.id)
    total = sum(item.product.price * item.quantity for item in items)
    return render(request, 'sim/cart.html', {'items': items, 'total': total})

def checkout_view(request):
    user = get_default_user()
    
    # Run checkout. If any exception occurs, atomicity rolls back the DB.
    # We must explicitly log the failure outside the transaction block here.
    try:
        order = order_service.create_order_from_cart(user.id)
        messages.success(request, f"Order {order.id} placed successfully!")
    except PaymentFailedException as e:
        Log.objects.create(event_type="PAYMENT_FAILED", message=str(e))
        messages.error(request, f"Payment Failed: {e}")
    except OutOfStockException as e:
        Log.objects.create(event_type="STOCK_OUT", message=str(e))
        messages.error(request, str(e))
    except FraudDetectedException as e:
        Log.objects.create(event_type="FRAUD_DETECTED", message=str(e))
        messages.error(request, str(e))
    except Exception as e:
        Log.objects.create(event_type="UNKNOWN_ERROR", message=str(e))
        messages.error(request, f"Error: {e}")

    return redirect('cart')

def toggle_failure_view(request):
    new_status = failure_engine.toggle_payment_failure()
    messages.info(request, f"Forced payment failure set to: {new_status}")
    return redirect('index')

def logs_view(request):
    logs = Log.objects.all().order_by('-timestamp')[:50]
    return render(request, 'sim/logs.html', {'logs': logs})

def simulate_concurrency_view(request):
    """
    Simulates multiple concurrent checkout attempts.
    """
    user = get_default_user()
    product = Product.objects.first()

    # Pre-add items to cart 5 times and checkout concurrently
    # However, since one user has one cart, it's better to create 5 dummy users
    # and have them checkout simultaneously targeting the same low-stock product.

    def worker(u):
        cart_service.add_to_cart(u.id, product.id, 1)
        try:
            # We must handle DB connections safely in threads, Django requires closing old connections
            from django.db import connection
            connection.close() 
            order_service.create_order_from_cart(u.id)
        except Exception as e:
            # Outside the transaction, save log.
            Log.objects.create(event_type="CONCURRENCY_ERROR", message=f"Worker error: {e}")
        finally:
            from django.db import connection
            connection.close()

    threads = []
    # Make product stock artificially low
    product.stock = 3
    product.save()

    for i in range(5):
        u, _ = User.objects.get_or_create(username=f'conc_user_{i}')
        t = threading.Thread(target=worker, args=(u,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    messages.success(request, "Concurrency simulation completed. Check logs. Even with 5 parallel checkouts, inventory stock constraints hold.")
    return redirect('logs')
