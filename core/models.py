from django.db import models
from django.contrib.auth.models import AbstractUser, Group, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone 

# Create your models here.
class CoreBaseModel(models.Model):
    created_at = models.DateTimeField(editable=False, auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.id:  # Only set created_at for new instances
            self.created_at = timezone.now()
        self.updated_at = timezone.now()  # Always update updated_at
        return super().save(*args, **kwargs)

class Address(CoreBaseModel):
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
    
class WorkSpace(CoreBaseModel):
    id = models.CharField(max_length=1000, primary_key=True)
    name = models.TextField(default="")
    description = models.TextField(default="")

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

    workspace = models.ManyToManyField(WorkSpace, verbose_name="workspaces")

    objects = UserManager()

    def __str__(self):
        return self.username


class FormView(CoreBaseModel):
    id = models.CharField(max_length=1000, primary_key=True)
    description = models.TextField(default="")
    controller = models.CharField(null=False, max_length=1000)
    ui = models.CharField(null=False, max_length=1000)
    addon = models.CharField(null=False, max_length=1000, default="")
    dashboardLayouting = models.BooleanField(default=True)

class ListView(CoreBaseModel):
    id = models.CharField(max_length=1000, primary_key=True)
    description = models.TextField(default="")
    controller = models.CharField(null=False, max_length=1000)