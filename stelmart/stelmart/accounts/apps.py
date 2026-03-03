from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """
    App configuration for the accounts application.
    This app handles custom user authentication using email.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'stelmart.accounts'
    verbose_name = 'User Accounts'
