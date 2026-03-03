from django.db import models
from django.conf import settings
from django.utils.text import slugify
import uuid


class Category(models.Model):
    """
    Category model for organizing products.
    Allows products to be grouped by category.
    """
    
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Category Name'
    )
    
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Created At'
    )
    
    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Product model for the e-commerce store.
    
    Represents a product that can be purchased from the store.
    Includes details like name, description, price, stock, and image.
    
    Fields:
        name (str): Product name/title
        slug (str): URL-friendly version of the name
        description (str): Detailed product description
        price (decimal): Product price in dollars
        stock_quantity (int): Number of items available in stock
        category (Category): Product category (foreign key)
        image (image): Product image upload
        is_available (bool): Whether the product is available for purchase
        created_at (datetime): When the product was added
        updated_at (datetime): Last time the product was updated
    """
    
    # Generate unique slug for each product
    slug = models.SlugField(
        max_length=200,
        unique=True,
        blank=True
    )
    
    name = models.CharField(
        max_length=255,
        verbose_name='Product Name'
    )
    
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Price ($)'
    )
    
    stock_quantity = models.PositiveIntegerField(
        default=0,
        verbose_name='Stock Quantity'
    )
    
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        verbose_name='Category'
    )
    
    image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True,
        verbose_name='Product Image'
    )
    
    image_url = models.URLField(
        blank=True,
        null=True,
        verbose_name='Product Image URL'
    )
    
    is_available = models.BooleanField(
        default=True,
        verbose_name='Is Available'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Created At'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Updated At'
    )
    
    class Meta:
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Auto-generate slug if not provided
        if not self.slug:
            self.slug = slugify(self.name)
        
        super().save(*args, **kwargs)


class Order(models.Model):
    """
    Order model - represents a customer order.
    
    Stores order information including customer, total amount,
    shipping address, and order status.
    
    Fields:
        user (CustomUser): The user who placed the order
        order_number (str): Unique order identifier
        total_amount (decimal): Total order amount
        shipping_address (str): Delivery address
        status (str): Order status (pending, processing, shipped, delivered)
        order_date (datetime): When the order was placed
        created_at (datetime): When the order was created
        updated_at (datetime): Last time the order was updated
    """
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='User'
    )
    
    order_number = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Order Number'
    )
    
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Total Amount ($)'
    )
    
    shipping_address = models.TextField(
        verbose_name='Shipping Address'
    )
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('processing', 'Processing'),
            ('shipped', 'Shipped'),
            ('delivered', 'Delivered'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending',
        verbose_name='Status'
    )
    
    order_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Order Date'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Created At'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Updated At'
    )
    
    class Meta:
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
        ordering = ['-order_date']
    
    def __str__(self):
        return f"Order #{self.order_number}"
    
    def save(self, *args, **kwargs):
        # Auto-generate order number using UUID if not provided
        if not self.order_number:
            # Generate a unique order number: ORD- + UUID (first 8 chars)
            # Total length: 4 (ORD-) + 8 = 12 characters (well under 20)
            unique_id = uuid.uuid4().hex[:8].upper()
            self.order_number = f"ORD-{unique_id}"
        
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    """
    OrderItem model - links products to orders.
    
    Represents a single product within an order with quantity and price.
    
    Fields:
        order (Order): The order this item belongs to
        product (Product): The product being ordered
        quantity (int): Number of this product ordered
        price (decimal): Price at the time of order
        created_at (datetime): When the item was added
    """
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Order'
    )
    
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='order_items',
        verbose_name='Product'
    )
    
    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name='Quantity'
    )
    
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Price at Order Time ($)'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Created At'
    )
    
    class Meta:
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    def get_subtotal(self):
        """Calculate the subtotal for this order item."""
        return self.price * self.quantity
