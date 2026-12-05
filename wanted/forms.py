from django import forms

from items.models import Category

from .models import SearchRequest

ORDERINGS = {
    "new": ("-created_on", "-pk"),
    "old": ("created_on", "pk"),
    "category": ("category__name", "-created_on", "-pk"),
}


class RequestFilterForm(forms.Form):
    q = forms.CharField(
        label="Что ищут", max_length=200, required=False,
    )
    created_on = forms.DateField(
        label="Дата добавления", required=False, input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        error_messages={"invalid": "Укажите дату в формате ГГГГ-ММ-ДД."},
    )
    category = forms.ModelChoiceField(
        label="Категория", queryset=Category.objects.all(), required=False,
        empty_label="Все категории",
    )
    ordering = forms.ChoiceField(
        label="Сортировка", required=False, initial="new",
        choices=[
            ("new", "Сначала новые"), ("old", "Сначала старые"),
            ("category", "По категории"),
        ],
    )


class SearchRequestForm(forms.ModelForm):
    class Meta:
        model = SearchRequest
        fields = ("query", "category", "max_price")
        widgets = {
            "query": forms.TextInput(
                attrs={"placeholder": "Например, атлас звёздного неба"}
            )
        }
        help_texts = {
            "category": "Если не выбрана, поиск идёт по всем категориям.",
            "max_price": "Оставьте пустым, если бюджет не ограничен.",
        }
