"""
Context processors for store app.
Provides global context variables for templates.
"""


def cart_count(request):
    """
    Add cart item count to all templates.
    Returns the total number of items in the cart.
    """
    cart = request.session.get('stelmart_cart', {})
    total_items = sum(cart.values())
    return {'cart_item_count': total_items}
