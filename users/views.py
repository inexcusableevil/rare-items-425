from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from rarefinder.utils import DataMixin
from .forms import CustomUserCreationForm, UserProfileForm
from .models import User


class RegisterView(DataMixin, CreateView):
    model = User
    form_class = CustomUserCreationForm
    template_name = "registration/form.html"
    title_page = "Регистрация"
    success_url = reverse_lazy("users:register_done")


class RegistrationDoneView(DataMixin, TemplateView):
    template_name = "registration/register_done.html"
    title_page = "Регистрация завершена"


class ProfileUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = "registration/profile.html"
    title_page = "Мой профиль"
    success_url = reverse_lazy("users:profile")

    def get_object(self, queryset=None):
        # Изменять можно только себя, независимо от переданного POST/GET.
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Данные профиля сохранены.")
        return super().form_valid(form)
