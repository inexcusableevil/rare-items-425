from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse

from .slugs import make_item_slug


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

    image = models.ImageField(
        "Фотография", upload_to="items/%Y/%m/", blank=True
    )
    slug = models.SlugField(
        "Адрес страницы", max_length=120, unique=True, blank=True
    )
    is_budget = models.GeneratedField(
        expression=models.Case(
            models.When(price__lte=5000, then=models.Value(True)),
            default=models.Value(False),
            output_field=models.BooleanField(),
        ),
        output_field=models.BooleanField(),
        db_persist=True,
        verbose_name="Цена до 5 000 ₽ включительно",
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

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = make_item_slug(self.title)
        return super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("items:by_slug", kwargs={"slug": self.slug})
