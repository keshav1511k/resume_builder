from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

# Create your models here.
class Profile_pic(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    pimage = models.ImageField(
        upload_to='profile',
        default='ferrari.jpg'
    )

class CustomUser(AbstractUser):
    phone = models.CharField(max_length=15)
    gender = models.CharField(
        max_length=10,
        choices=[
            ("Male", "Male"),
            ("Female", "Female"),
            ("Other", "Other"),
        ]
    )
    date_of_birth = models.DateField(
        null=True,
        blank=True
    )