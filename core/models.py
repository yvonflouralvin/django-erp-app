from django.db import models
from django.contrib.auth.models import AbstractUser, Group, BaseUserManager, PermissionsMixin
from django.db import models

# Create your models here.


class Address(models.Model):
    street = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    zipcode = models.CharField(max_length=100)


class UserManager(BaseUserManager):
    def create_user(self, username, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        return self.create_user(username, email, password, **extra_fields)


class User(AbstractUser,  PermissionsMixin):
    # Ajouter des champs personnalisés ici
    date_of_birth = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=30, null=True, blank=True) 
    name = models.CharField(max_length=250, null=True, blank=True)
    sexe = models.CharField(choices=[('m', 'Masculin'), ('f', 'Feminin')], default='m')
    # Ajoutez autant de champs que nécessaire

    # Modifier ou ajouter le related_name pour éviter les conflits
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='custom_user_permissions',  # Nouveau nom de la relation inverse
        blank=True,
        help_text='The permissions this user has.',
        verbose_name='user permissions',
    )

    # Ajouter un related_name explicite pour éviter le conflit
    groups = models.ManyToManyField(
        Group,
        related_name='custom_user_groups',  # Nouveau nom pour la relation inverse
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups'
    )

    objects = UserManager()

    def __str__(self):
        return self.username

class ListView(models.Model):
    id = models.CharField(max_length=1000, primary_key=True)
    description = models.TextField(default="")
    controller = models.CharField(null=False, max_length=1000)