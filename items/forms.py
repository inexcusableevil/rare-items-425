from uuid import uuid4

from django import forms

from .models import Category, Item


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


class ItemCreateForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ("title", "category", "description", "price", "image")
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}
        help_texts = {"image": "JPEG, PNG или WebP. До 5 МБ."}

    def clean_image(self):
        image = self.cleaned_data["image"]
        if not image:
            return image
        if image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Размер фотографии превышает 5 МБ.")
        extensions = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}
        extension = extensions.get(image.image.format)
        if extension is None:
            raise forms.ValidationError("Загрузите JPEG, PNG или WebP.")
        image.name = f"{uuid4().hex}.{extension}"
        return image
