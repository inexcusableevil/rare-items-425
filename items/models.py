from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField("Название", max_length=100, unique=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name


class Item(models.Model):
    title = models.CharField("Название", max_length=200)
    description = models.TextField("Описание", blank=True)
    price = models.PositiveIntegerField(
        "Цена, ₽", validators=[MinValueValidator(1),
                               MaxValueValidator(999_999_999)]
    )
    category = models.ForeignKey(
        Category, models.PROTECT, related_name="items",
        verbose_name="Категория",
    )

    class Meta:
        ordering = ("price", "pk")
        verbose_name = "Предмет"
        verbose_name_plural = "Предметы"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gt=0), name="item_price_gt_zero"
            )
        ]

    def __str__(self):
        return self.title
