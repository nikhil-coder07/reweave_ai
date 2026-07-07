from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email        = models.EmailField(unique=True)
    full_name    = models.CharField(max_length=150)
    is_active    = models.BooleanField(default=True)
    is_staff     = models.BooleanField(default=False)
    date_joined  = models.DateTimeField(auto_now_add=True)

    # Factory profile (embedded)
    factory_name     = models.CharField(max_length=200, blank=True)
    factory_location = models.CharField(max_length=200, blank=True)
    factory_type     = models.CharField(max_length=100, blank=True,
                        help_text='e.g. Weaving, Dyeing, Garment')
    factory_capacity = models.CharField(max_length=100, blank=True,
                        help_text='e.g. 5000 kg/month')
    phone            = models.CharField(max_length=20, blank=True)

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['full_name']

    objects = UserManager()

    class Meta:
        db_table = 'users'

    def __str__(self):
        return f"{self.full_name} — {self.factory_name}"