from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Category, Product, Order, OrderItem


def home(request):
    """
    Home page view.
    Displays featured products and categories.
    """
    featured_products = Product.objects.filter(is_available=True)[:8]
    categories = Category.objects.all()
    
    context = {
        'featured_products': featured_products,
        'categories': categories,
    }
    return render(request, 'store/home.html', context)


def product_list(request):
    """
    Product list view.
    Displays all available products with pagination and filtering.
    """
    products = Product.objects.filter(is_available=True)
    categories = Category.objects.all()
    
    # Filter by category if provided
    category = request.GET.get('category')
    if category:
        products = products.filter(category__name=category)
    
    # Search functionality
    search = request.GET.get('search')
    if search:
        products = products.filter(name__icontains=search)
    
    # Pagination - 12 products per page
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'products': page_obj,
        'categories': categories,
        'page_obj': page_obj,
    }
    return render(request, 'store/product_list.html', context)


def product_detail(request, slug):
    """
    Product detail view.
    Displays detailed information about a single product.
    """
    product = get_object_or_404(Product, slug=slug, is_available=True)
    related_products = Product.objects.filter(
        category=product.category
    ).exclude(id=product.id)[:4]
    
    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'store/product_detail.html', context)


def category_products(request, category_name):
    """
    Category products view.
    Displays products belonging to a specific category with pagination.
    """
    category = get_object_or_404(Category, name=category_name)
    products = Product.objects.filter(category=category, is_available=True)
    
    # Pagination - 12 products per page
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'products': page_obj,
        'page_obj': page_obj,
    }
    return render(request, 'store/category_products.html', context)


def cart(request):
    """
    Cart view.
    Displays items in the shopping cart.
    """
    # Get cart from session with namespace
    cart = request.session.get('stelmart_cart', {})
    
    cart_items = []
    total = 0
    
    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            subtotal = product.price * quantity
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
            })
            total += subtotal
        except Product.DoesNotExist:
            continue
    
    # Check if user is authenticated
    user_authenticated = request.user.is_authenticated
    
    context = {
        'cart_items': cart_items,
        'total': total,
        'user_authenticated': user_authenticated,
    }
    return render(request, 'store/cart.html', context)


def add_to_cart(request, product_id):
    """
    Add a product to the cart.
    Session-based for all users.
    """
    product = get_object_or_404(Product, id=product_id, is_available=True)
    
    # Get cart from session with namespace
    cart = request.session.get('stelmart_cart', {})
    
    # Get current quantity in cart
    current_qty = cart.get(str(product_id), 0)
    
    # Check stock availability
    if product.stock_quantity <= current_qty:
        messages.error(request, f'Sorry, only {product.stock_quantity} items available in stock!')
        return redirect('store:product_detail', slug=product.slug)
    
    # Add or update product quantity
    if str(product_id) in cart:
        cart[str(product_id)] += 1
    else:
        cart[str(product_id)] = 1
    
    # Save cart to session with namespace
    request.session['stelmart_cart'] = cart
    messages.success(request, f'{product.name} added to cart!')
    return redirect('store:cart')


def remove_from_cart(request, item_id):
    """
    Remove a product from the cart.
    Session-based for all users.
    """
    cart = request.session.get('stelmart_cart', {})
    
    if str(item_id) in cart:
        del cart[str(item_id)]
        request.session['stelmart_cart'] = cart
        messages.success(request, 'Item removed from cart!')
    
    return redirect('store:cart')


def update_cart(request, item_id):
    """
    Update the quantity of a product in the cart.
    Session-based for all users.
    """
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart = request.session.get('stelmart_cart', {})
        
        if str(item_id) in cart:
            # Validate stock before updating
            try:
                product = Product.objects.get(id=item_id, is_available=True)
                if quantity > product.stock_quantity:
                    messages.error(request, f'Sorry, only {product.stock_quantity} items available in stock!')
                    return redirect('store:cart')
            except Product.DoesNotExist:
                messages.error(request, 'Product not found!')
                return redirect('store:cart')
            
            if quantity > 0:
                cart[str(item_id)] = quantity
            else:
                del cart[str(item_id)]
            
            request.session['stelmart_cart'] = cart
            messages.success(request, 'Cart updated!')
        else:
            messages.error(request, 'Item not found in cart!')
    
    return redirect('store:cart')


@login_required
def checkout(request):
    """
    Checkout view.
    Processes the order and creates order records.
    """
    cart = request.session.get('stelmart_cart', {})
    
    if not cart:
        messages.error(request, 'Your cart is empty!')
        return redirect('store:product_list')
    
    # Calculate total
    total = 0
    order_items = []
    
    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            subtotal = product.price * quantity
            total += subtotal
            order_items.append({
                'product': product,
                'quantity': quantity,
                'price': product.price,
            })
        except Product.DoesNotExist:
            continue
    
    if request.method == 'POST':
        shipping_address = request.POST.get('shipping_address')
        
        # Validate stock for all items before creating order
        for item in order_items:
            if item['product'].stock_quantity < item['quantity']:
                messages.error(request, f'Sorry, {item["product"].name} does not have enough stock. Only {item["product"].stock_quantity} available.')
                return redirect('store:cart')
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            total_amount=total,
            shipping_address=shipping_address,
            status='pending'
        )
        
        # Create order items and decrement stock
        for item in order_items:
            product = item['product']
            # Decrement stock
            product.stock_quantity -= item['quantity']
            if product.stock_quantity <= 0:
                product.is_available = False
            product.save()
            
            # Create order item
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=item['quantity'],
                price=item['price']
            )
        
        # Clear cart
        request.session['stelmart_cart'] = {}
        
        messages.success(request, f'Order #{order.order_number} placed successfully!')
        return redirect('store:order_detail', order_number=order.order_number)
    
    context = {
        'cart_items': order_items,
        'total': total,
    }
    return render(request, 'store/checkout.html', context)


@login_required
def order_list(request):
    """
    Order list view.
    Displays all orders for the current user.
    """
    orders = Order.objects.filter(user=request.user).order_by('-order_date')
    
    context = {
        'orders': orders,
    }
    return render(request, 'store/order_list.html', context)


@login_required
def order_detail(request, order_number):
    """
    Order detail view.
    Displays detailed information about a specific order.
    """
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    
    context = {
        'order': order,
    }
    return render(request, 'store/order_detail.html', context)
