from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class UniqueEmailMixin:
    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        matches = User.objects.filter(email__iexact=email)
        if self.instance.pk:
            matches = matches.exclude(pk=self.instance.pk)
        if matches.exists():
            raise forms.ValidationError("Этот адрес уже используется.")
        return email

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Введите имя длиной от двух символов.")
        return name


class CustomUserCreationForm(UniqueEmailMixin, UserCreationForm):
    email = forms.EmailField(label="Электронная почта", required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "name", "email")

    field_order = ("username", "name", "email", "password1", "password2")


class UserProfileForm(UniqueEmailMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ("name", "email")
