from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models


class CustomUserManager(BaseUserManager):
    """
    Custom manager for CustomUser model.
    Provides methods to create regular users and superusers.
    """
    
    def create_user(self, email, first_name, last_name, password=None, **extra_fields):
        """
        Create and save a regular user with the given email and password.
        """
        if not email:
            raise ValueError('Users must have an email address')
        
        # Normalize the email address (lowercase domain)
        email = self.normalize_email(email)
        
        # Create user instance
        user = self.model(
            email=email,
            first_name=first_name,
            last_name=last_name,
            **extra_fields
        )
        
        # Set password using Django's set_password method
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, first_name, last_name, password=None, **extra_fields):
        """
        Create and save a superuser with the given email and password.
        """
        # Set default values for superuser fields
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        # Validate superuser permissions
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, first_name, last_name, password, **extra_fields)


class CustomUser(AbstractBaseUser):
    """
    Custom User model for Stelmart e-commerce store.
    
    This model uses email as the unique identifier for authentication
    instead of the default username. It extends Django's AbstractBaseUser
    to provide full control over the user model.
    
    Fields:
        email (str): Unique email address used for login
        first_name (str): User's first name
        last_name (str): User's last name
        phone (str): Optional phone number
        is_active (bool): Whether the user account is active
        is_staff (bool): Whether the user can access the admin site
        date_joined (datetime): When the user account was created
    """
    
    # Email is used as the unique identifier instead of username
    email = models.EmailField(
        unique=True,
        max_length=255,
        verbose_name='Email Address'
    )
    
    first_name = models.CharField(
        max_length=100,
        verbose_name='First Name'
    )
    
    last_name = models.CharField(
        max_length=100,
        verbose_name='Last Name'
    )
    
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name='Phone Number'
    )
    
    # Account status and permissions
    is_active = models.BooleanField(
        default=True,
        verbose_name='Active'
    )
    
    is_staff = models.BooleanField(
        default=False,
        verbose_name='Staff Status'
    )
    
    # Timestamp for account creation
    date_joined = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date Joined'
    )
    
    # Use our custom manager
    objects = CustomUserManager()
    
    # Set email as the USERNAME_FIELD for authentication
    USERNAME_FIELD = 'email'
    
    # Required fields when creating a user via createsuperuser
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']
    
    def __str__(self):
        """Return the user's email as string representation."""
        return self.email
    
    def get_full_name(self):
        """Return the user's full name."""
        return f"{self.first_name} {self.last_name}"
    
    def get_short_name(self):
        """Return the user's first name."""
        return self.first_name
