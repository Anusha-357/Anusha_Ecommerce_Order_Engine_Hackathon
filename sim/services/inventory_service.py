from sim.models import Product
from sim.core.lock_manager import acquire_lock

class OutOfStockException(Exception):
    pass

def reserve_stock(product_id, quantity):
    """
    Reserves stock using row-level locking.
    Must be called within a transaction.
    """
    # Lock the specific product row
    product = acquire_lock(Product.objects.filter(id=product_id)).first()
    
    if not product:
        raise Exception(f"Product {product_id} not found.")

    if product.stock < quantity:
        raise OutOfStockException(f"Not enough stock for {product.name}. Requested: {quantity}, Available: {product.stock}")

    product.stock -= quantity
    product.save()
    return product

def release_stock(product_id, quantity):
    """
    Restores stock. Typically used if a transaction failure isn't covering it.
    Since we are using atomic transactions, database rollback often handles this,
    but having explicit logic is good for specific compensating transactions.
    """
    product = acquire_lock(Product.objects.filter(id=product_id)).first()
    if product:
        product.stock += quantity
        product.save()
    return product
