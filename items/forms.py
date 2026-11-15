from django import forms

from .models import Category


class ItemSearchForm(forms.Form):
    q = forms.CharField(
        label="Название или описание", max_length=200, required=False,
        widget=forms.TextInput(attrs={"placeholder": "Например, атлас"}),
    )
    category = forms.ModelChoiceField(
        label="Категория", queryset=Category.objects.all(), required=False,
        empty_label="Все категории",
    )
    max_price = forms.IntegerField(
        label="Максимальная цена, ₽", min_value=1, max_value=999_999_999,
        required=False,
        error_messages={
            error: "Укажите положительную цену (до 9 цифр)."
            for error in ("invalid", "min_value", "max_value")
        },
    )
