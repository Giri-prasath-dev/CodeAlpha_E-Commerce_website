"""
Django management command to add Indian products with INR prices.
"""
from decimal import Decimal
from django.core.management.base import BaseCommand
from stelmart.store.models import Category, Product


class Command(BaseCommand):
    help = 'Add products with Indian Rupee (INR) prices'

    def handle(self, *args, **options):
        self.stdout.write('Adding Indian products...')

        # Create categories
        categories = {
            'Electronics': Category.objects.get_or_create(
                name='Electronics',
                defaults={'description': 'Electronic devices'}
            )[0],
            'Clothing': Category.objects.get_or_create(
                name='Clothing',
                defaults={'description': 'Fashionable clothing'}
            )[0],
            'Books': Category.objects.get_or_create(
                name='Books',
                defaults={'description': 'Books'}
            )[0],
        }

        # Products with INR prices (simple format)
        products = [
            {'name': 'Wireless Headphones', 'price': Decimal('2999'), 'category': 'Electronics', 'stock': 50},
            {'name': 'Power Bank', 'price': Decimal('1499'), 'category': 'Electronics', 'stock': 40},
            {'name': 'USB Hub', 'price': Decimal('999'), 'category': 'Electronics', 'stock': 30},
            {'name': 'Cotton T-Shirt', 'price': Decimal('599'), 'category': 'Clothing', 'stock': 100},
            {'name': 'Jeans', 'price': Decimal('1499'), 'category': 'Clothing', 'stock': 50},
            {'name': 'Python Book', 'price': Decimal('499'), 'category': 'Books', 'stock': 25},
            {'name': 'JavaScript Guide', 'price': Decimal('449'), 'category': 'Books', 'stock': 20},
        ]

        # Create products
        for prod in products:
            Product.objects.get_or_create(
                name=prod['name'],
                defaults={
                    'description': f'Quality {prod["name"]}',
                    'price': prod['price'],
                    'stock_quantity': prod['stock'],
                    'category': categories[prod['category']],
                    'is_available': True
                }
            )

        self.stdout.write(self.style.SUCCESS(f'Added {len(products)} products in INR'))
