"""
Django management command to add sample data for testing.
"""
from decimal import Decimal
from django.core.management.base import BaseCommand
from stelmart.store.models import Category, Product


class Command(BaseCommand):
    help = 'Add sample data to the database'

    def handle(self, *args, **options):
        self.stdout.write('Adding sample data...')

        # Create categories
        categories = {
            'Electronics': Category.objects.get_or_create(
                name='Electronics',
                defaults={'description': 'Electronic devices and gadgets'}
            )[0],
            'Clothing': Category.objects.get_or_create(
                name='Clothing',
                defaults={'description': 'Fashionable clothing'}
            )[0],
            'Books': Category.objects.get_or_create(
                name='Books',
                defaults={'description': 'Books and publications'}
            )[0],
        }

        # Sample products (simple and readable)
        products = [
            {'name': 'Wireless Headphones', 'price': Decimal('79.99'), 'category': 'Electronics', 'stock': 50},
            {'name': 'Bluetooth Speaker', 'price': Decimal('44.99'), 'category': 'Electronics', 'stock': 30},
            {'name': 'Cotton T-Shirt', 'price': Decimal('19.99'), 'category': 'Clothing', 'stock': 100},
            {'name': 'Denim Jeans', 'price': Decimal('49.99'), 'category': 'Clothing', 'stock': 50},
            {'name': 'Python Guide', 'price': Decimal('39.99'), 'category': 'Books', 'stock': 25},
            {'name': 'JavaScript Book', 'price': Decimal('34.99'), 'category': 'Books', 'stock': 20},
        ]

        # Create products
        for prod in products:
            Product.objects.get_or_create(
                name=prod['name'],
                defaults={
                    'description': f'High quality {prod["name"]}',
                    'price': prod['price'],
                    'stock_quantity': prod['stock'],
                    'category': categories[prod['category']],
                    'is_available': True
                }
            )

        self.stdout.write(self.style.SUCCESS(f'Successfully added {len(products)} products'))
