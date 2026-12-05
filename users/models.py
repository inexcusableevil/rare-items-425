from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    name = models.CharField("Имя для отображения", max_length=150)
    email = models.EmailField("Электронная почта", unique=True)
    REQUIRED_FIELDS = ["email", "name"]

    class Meta:
        ordering = ("name", "pk")
        verbose_name = "Коллекционер"
        verbose_name_plural = "Коллекционеры"

    def __str__(self):
        return self.name or self.username
