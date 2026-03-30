from sim.models import Cart, CartItem, Product, User

def get_or_create_cart(user_id):
    user = User.objects.get(id=user_id)
    cart, created = Cart.objects.get_or_create(user=user)
    return cart

def view_cart(user_id):
    cart = get_or_create_cart(user_id)
    return cart.items.all()

def add_to_cart(user_id, product_id, quantity=1):
    cart = get_or_create_cart(user_id)
    product = Product.objects.get(id=product_id)
    
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart, product=product,
        defaults={'quantity': quantity}
    )
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    return cart_item

def clear_cart(user_id):
    cart = get_or_create_cart(user_id)
    cart.items.all().delete()
