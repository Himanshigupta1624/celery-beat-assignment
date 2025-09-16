from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    timezone = models.CharField(max_length=64, default="Asia/Kolkata")
    email_opt_in = models.BooleanField(default=True)
    birthday = models.DateField(null=True, blank=True)
    anniversary = models.DateField(null=True, blank=True)


    def __str__(self):
        return self.username