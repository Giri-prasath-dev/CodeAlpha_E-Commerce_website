from django.apps import AppConfig


class StoreConfig(AppConfig):
    """
    App configuration for the store application.
    This app handles products and orders for the e-commerce store.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'stelmart.store'
    verbose_name = 'E-commerce Store'
