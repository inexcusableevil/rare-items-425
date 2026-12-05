from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.functions import Coalesce
from django.urls import reverse
from django.utils.timezone import localdate


class SearchRequestQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status=SearchRequest.Status.ACTIVE)

    def with_details(self):
        return self.select_related("user", "category")


class SearchRequest(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Активен"
        CANCELLED = "cancelled", "Отменён"

    objects = SearchRequestQuerySet.as_manager()

    DUPLICATE_MESSAGE = "Такой активный запрос у коллекционера уже есть."

    query = models.CharField("Что ищете", max_length=200)
    query_key = models.CharField(max_length=600, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, models.PROTECT,
        related_name="search_requests",
        verbose_name="Коллекционер",
    )
    category = models.ForeignKey(
        "items.Category", models.PROTECT, related_name="search_requests",
        null=True, blank=True, verbose_name="Категория",
    )
    max_price = models.PositiveIntegerField(
        "Максимальная цена, ₽", null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(999_999_999)],
    )
    created_on = models.DateField("Дата добавления", default=localdate)
    status = models.CharField(
        "Статус", max_length=10, choices=Status.choices,
        default=Status.ACTIVE,
    )

    class Meta:
        ordering = ("-created_on", "-pk")
        verbose_name = "Поисковый запрос"
        verbose_name_plural = "Поисковые запросы"
        permissions = [
            ("cancel_searchrequest", "Может отменять любые поисковые запросы"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(max_price__gt=0),
                name="request_max_price_gt_zero",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=("active", "cancelled")),
                name="request_known_status",
            ),
            models.UniqueConstraint(
                "user", "query_key", Coalesce("category", 0),
                Coalesce("max_price", 0),
                condition=models.Q(status="active"),
                name="unique_active_search_request",
            ),
        ]

    def __str__(self):
        return self.query

    def has_active_duplicate(self):
        if self.status != self.Status.ACTIVE or not self.user_id:
            return False
        if not self.query.strip():
            return False
        return type(self).objects.active().filter(
            user_id=self.user_id, query_key=self.query.strip().casefold(),
            category_id=self.category_id, max_price=self.max_price,
        ).exclude(pk=self.pk).exists()

    def clean(self):
        super().clean()
        if self.has_active_duplicate():
            raise ValidationError(self.DUPLICATE_MESSAGE)

    def save(self, *args, **kwargs):
        self.query = self.query.strip()
        self.query_key = self.query.casefold()
        fields = kwargs.get("update_fields")
        if fields is not None and "query" in fields:
            kwargs["update_fields"] = {*fields, "query_key"}
        return super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("wanted:detail", kwargs={"pk": self.pk})

    def cancel(self):
        """Мягкая отмена: строка и её связи остаются в базе."""
        changed = type(self).objects.active().filter(pk=self.pk).update(
            status=self.Status.CANCELLED
        )
        self.status = self.Status.CANCELLED
        return bool(changed)
