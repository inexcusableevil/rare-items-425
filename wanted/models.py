from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.timezone import localdate


class SearchRequest(models.Model):
    ACTIVE = "active"
    CANCELLED = "cancelled"
    STATUSES = [(ACTIVE, "Активен"), (CANCELLED, "Отменён")]

    query = models.CharField("Что ищете", max_length=200)
    user = models.ForeignKey(
        "users.User", models.PROTECT, related_name="search_requests",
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
        "Статус", max_length=10, choices=STATUSES, default=ACTIVE
    )

    class Meta:
        ordering = ("-created_on", "-pk")
        verbose_name = "Поисковый запрос"
        verbose_name_plural = "Поисковые запросы"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(max_price__gt=0),
                name="request_max_price_gt_zero",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=("active", "cancelled")),
                name="request_known_status",
            ),
        ]

    def __str__(self):
        return self.query
