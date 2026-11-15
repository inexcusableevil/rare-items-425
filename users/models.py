from django.db import models


class User(models.Model):
    name = models.CharField("Имя", max_length=100)
    email = models.EmailField("Электронная почта", unique=True)

    class Meta:
        ordering = ("name", "pk")
        verbose_name = "Коллекционер"
        verbose_name_plural = "Коллекционеры"

    def __str__(self):
        return self.name
